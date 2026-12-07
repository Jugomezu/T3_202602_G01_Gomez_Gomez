"""Calcula las firmas hidrologicas observadas de la cuenca del rio Fonce (24027010) y los 3 episodios de F8.

Entradas (diagnostico observacional; no modifica ni alimenta modelos de simulacion)
  datos/camels_col/Hydromet_data_24027010.txt              caudal diario observado en San Gil (m3/s)
  resultados/forzantes_unidades/forzantes_diarias_cuenca_24027010.csv  P=(IMERG+PL)/2 y ETp diarios (mm)
  datos/tarea1/flujo_base_bfi.csv                          referencia BFI de la T1 (Ladson et al. 2013)

Salidas (resultados/firmas/)
  firmas_observadas_cuenca_24027010.csv   firmas globales 1998-2022 (FDC, S_FDC, Q/P, BFI, Q95/Q5)
  fdc_observada_24027010.csv              curva de duracion de caudales observada
  firmas_episodios_f8.csv                 firmas y balance observados en los 3 episodios de 90 dias
  fig_fdc_observada_24027010.png          curva de duracion de caudales (log) con percentiles clave
  fig_episodios_observados_f8.png         hidrogramas, flujo base y lluvia en los 3 episodios

Uso, desde la carpeta de la entrega:
  python codigo/08_firmas_observadas_f8.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
TXT_CAUDAL = RAIZ / "datos/camels_col/Hydromet_data_24027010.txt"
CSV_FORZ = RAIZ / "resultados/forzantes_unidades/forzantes_diarias_cuenca_24027010.csv"
CSV_BFI_T1 = RAIZ / "datos/tarea1/flujo_base_bfi.csv"
DIR_OUT = RAIZ / "resultados/firmas"

AREA_KM2 = 2098.85
FACTOR_M3S_A_MMD = 86.4 / AREA_KM2  # 1 m3/s * 86400 s/d / (2098.85e6 m2) * 1000 mm/m
ALPHA_LH = 0.925                    # parametro estandar del filtro Lyne-Hollick (Ladson et al. 2013)
BORDE_PAD = 30                      # dias de reflexion/descarte por borde en cada tramo continuo

EPISODIOS_F8 = [
    ("1_humedo_creciente", "Humedo (La Nina 2022)", "2022-10-01", "2022-12-29"),
    ("2_seco_estiaje", "Seco (El Nino 2015-2016)", "2015-12-14", "2016-03-12"),
    ("3_transicion", "Intermedio / Transicion (2017-2018)", "2017-10-24", "2018-01-21"),
]


def filtro_lyne_hollick_tramo(q_tramo, alpha=ALPHA_LH):
    """Filtro digital recursivo de Lyne-Hollick en 3 pasadas (adelante-atras-adelante) con reflexion."""
    n = len(q_tramo)
    pad = min(BORDE_PAD, n - 1)
    serie = np.concatenate([q_tramo[pad:0:-1], q_tramo, q_tramo[-2:-pad - 2:-1]]) if pad > 0 else q_tramo.copy()

    def pasada(x):
        qf = np.zeros_like(x)
        qf[0] = x[0] * 0.5
        for i in range(1, len(x)):
            qf[i] = alpha * qf[i - 1] + 0.5 * (1.0 + alpha) * (x[i] - x[i - 1])
            if qf[i] < 0.0:
                qf[i] = 0.0
            if qf[i] > x[i]:
                qf[i] = x[i]
        return x - qf

    qb = pasada(serie)          # pasada 1: adelante
    qb = pasada(qb[::-1])[::-1] # pasada 2: atras
    qb = pasada(qb)             # pasada 3: adelante
    qb = np.clip(qb, 0.0, serie)
    return qb[pad:pad + n] if pad > 0 else qb


def separar_flujo_base(serie_q):
    """Aplica Lyne-Hollick solo en tramos continuos sin huecos (nunca interpola vacios)."""
    qb_total = pd.Series(np.nan, index=serie_q.index, dtype=float)
    es_valido = serie_q.notna()
    id_tramo = (es_valido != es_valido.shift()).cumsum()

    for _, grp in serie_q[es_valido].groupby(id_tramo[es_valido]):
        if len(grp) < 15:
            continue
        qb_vals = filtro_lyne_hollick_tramo(grp.values)
        qb_total.loc[grp.index] = qb_vals
    return qb_total


def calcular_firmas_bloque(df_sub):
    """Calcula firmas hidrologicas observadas sobre las filas con caudal valido de df_sub."""
    v = df_sub.dropna(subset=["q_obs_mm_d"]).copy()
    q_mm = v["q_obs_mm_d"].values
    p_mm = v["p_mm"].values
    etp_mm = v["etp_mm"].values

    q5 = float(np.percentile(q_mm, 5))     # caudal bajo (superado 95 % del tiempo)
    q33 = float(np.percentile(q_mm, 67))   # superado 33 % del tiempo
    q50 = float(np.percentile(q_mm, 50))   # mediana
    q66 = float(np.percentile(q_mm, 34))   # superado 66 % del tiempo
    q95 = float(np.percentile(q_mm, 95))   # caudal alto (superado 5 % del tiempo)

    # Pendiente de la parte central de la FDC (entre 33 % y 66 % de excedencia).
    s_fdc_ln = float((np.log(q33) - np.log(q66)) / (0.66 - 0.33))
    s_fdc_log10 = float((np.log10(q33) - np.log10(q66)) / (0.66 - 0.33))

    qb_valid = v["qb_mm_d"].dropna()
    bfi = float(qb_valid.sum() / v.loc[qb_valid.index, "q_obs_mm_d"].sum())

    return {
        "n_dias_calendario": int(len(df_sub)),
        "n_dias_q_valido": int(len(v)),
        "p_total_mm": round(float(p_mm.sum()), 1),
        "etp_total_mm": round(float(etp_mm.sum()), 1),
        "q_total_mm": round(float(q_mm.sum()), 1),
        "p_media_mm_d": round(float(p_mm.mean()), 3),
        "etp_media_mm_d": round(float(etp_mm.mean()), 3),
        "q_media_mm_d": round(float(q_mm.mean()), 3),
        "q_media_m3_s": round(float(v["Caudal"].mean()), 2),
        "q_min_m3_s": round(float(v["Caudal"].min()), 2),
        "q_max_m3_s": round(float(v["Caudal"].max()), 2),
        "coef_escorrentia_Q_P": round(float(q_mm.sum() / p_mm.sum()), 4),
        "bfi_lyne_hollick": round(bfi, 4),
        "Q5_mm_d": round(q5, 3),
        "Q50_mm_d": round(q50, 3),
        "Q95_mm_d": round(q95, 3),
        "Q95_entre_Q5": round(float(q95 / q5), 2),
        "S_FDC_ln": round(s_fdc_ln, 4),
        "S_FDC_log10": round(s_fdc_log10, 4),
    }


def graficar(df, fdc_df, firmas_global):
    """Genera las graficas observacionales de FDC y de los 3 episodios de F8."""
    plt.rcParams.update({"font.size": 9.5, "axes.grid": True, "grid.alpha": 0.25})

    # 1. FDC observada
    fig, ax = plt.subplots(figsize=(7.2, 4.8), dpi=160)
    ax.plot(fdc_df["excedencia_pct"], fdc_df["q_mm_dia"], color="#1f78b4", linewidth=2.0, label="FDC observada (1998-2022)")
    ax.axvline(33.0, color="gray", linestyle=":", linewidth=1.0)
    ax.axvline(66.0, color="gray", linestyle=":", linewidth=1.0)
    ax.scatter([5.0, 50.0, 95.0],
               [firmas_global["Q95_mm_d"], firmas_global["Q50_mm_d"], firmas_global["Q5_mm_d"]],
               color="#d95f02", edgecolor="k", zorder=5, s=45, label="Q95 (5% exc.), Q50, Q5 (95% exc.)")
    ax.set_yscale("log")
    ax.set_xlim(0, 100)
    ax.set_xlabel("Probabilidad de excedencia (%)")
    ax.set_ylabel("Caudal especifico q (mm/dia)")
    ax.set_title(
        f"Curva de duracion de caudales observada - Rio Fonce (24027010)\n"
        f"S_FDC (ln) = {firmas_global['S_FDC_ln']:.2f} | Q95/Q5 = {firmas_global['Q95_entre_Q5']:.2f} | "
        f"BFI = {firmas_global['bfi_lyne_hollick']:.3f} | Q/P = {firmas_global['coef_escorrentia_Q_P']:.3f}"
    )
    ax.legend(loc="lower left")
    fig.tight_layout()
    fig.savefig(DIR_OUT / "fig_fdc_observada_24027010.png")
    plt.close(fig)

    # 2. 3 episodios de 90 dias
    fig, axes = plt.subplots(3, 1, figsize=(9.5, 8.2), dpi=160, sharex=False)
    for ax, (_, titulo, ini, fin) in zip(axes, EPISODIOS_F8):
        s = df.loc[ini:fin]
        ax.plot(s.index, s["q_obs_mm_d"], color="#1f78b4", linewidth=1.6, label="q observado (mm/d)")
        ax.plot(s.index, s["qb_mm_d"], color="#1b9e77", linestyle="--", linewidth=1.4, label="Flujo base Lyne-Hollick")
        ax.set_ylabel("q (mm/dia)")
        ax.set_title(f"{titulo}: {ini} a {fin} (P={s['p_mm'].sum():.0f} mm, Q={s['q_obs_mm_d'].sum():.0f} mm)")

        ax_p = ax.twinx()
        ax_p.bar(s.index, s["p_mm"], color="steelblue", alpha=0.30, width=0.8, label="P (mm/d)")
        ax_p.set_ylim(max(90.0, float(s["p_mm"].max()) * 2.2), 0.0)
        ax_p.set_ylabel("P (mm/dia)")
        ax_p.grid(False)
        if ax is axes[0]:
            ax.legend(loc="upper left", fontsize=8)
            ax_p.legend(loc="upper right", fontsize=8)

    fig.tight_layout()
    fig.savefig(DIR_OUT / "fig_episodios_observados_f8.png")
    plt.close(fig)


def main():
    DIR_OUT.mkdir(parents=True, exist_ok=True)
    forz = pd.read_csv(CSV_FORZ, parse_dates=["fecha"]).set_index("fecha")
    q_raw = pd.read_csv(TXT_CAUDAL, sep="\t")
    q_raw["fecha"] = pd.to_datetime(q_raw["Fecha"], format="%d/%m/%Y")
    q_raw = q_raw[(q_raw["fecha"] >= "1998-01-01") & (q_raw["fecha"] <= "2022-12-31")].set_index("fecha")

    df = forz.join(q_raw[["Caudal"]])
    df["q_obs_mm_d"] = df["Caudal"] * FACTOR_M3S_A_MMD
    df["qb_mm_d"] = separar_flujo_base(df["q_obs_mm_d"])

    # Firmas globales 1998-2022
    firmas_global = calcular_firmas_bloque(df)
    bfi_t1 = pd.read_csv(CSV_BFI_T1)
    firmas_global["bfi_t1_ladson_1998_2022"] = float(bfi_t1.loc[bfi_t1["periodo"] == "1998-2022", "bfi_ladson"].iloc[0])
    pd.DataFrame([{"periodo": "1998-2022", **firmas_global}]).to_csv(
        DIR_OUT / "firmas_observadas_cuenca_24027010.csv", index=False
    )

    # FDC observada en malla estandar de excedencia
    q_valid = np.sort(df["q_obs_mm_d"].dropna().values)[::-1]
    exc_datos = 100.0 * np.arange(1, len(q_valid) + 1) / (len(q_valid) + 1)
    malla_exc = np.array([0.1, 0.5, 1, 2, 5, 10, 20, 30, 33, 40, 50, 60, 66, 70, 80, 90, 95, 98, 99, 99.5, 99.9])
    q_malla = np.interp(malla_exc, exc_datos, q_valid)
    fdc_df = pd.DataFrame({
        "excedencia_pct": malla_exc,
        "q_mm_dia": np.round(q_malla, 4),
        "q_m3_s": np.round(q_malla / FACTOR_M3S_A_MMD, 2),
    })
    fdc_df.to_csv(DIR_OUT / "fdc_observada_24027010.csv", index=False)

    # Firmas de los 3 episodios F8
    filas_ep = []
    for eid, desc, ini, fin in EPISODIOS_F8:
        sub = df.loc[ini:fin]
        assert sub["Caudal"].notna().all(), f"Episodio {eid} tiene vacios en Q observado"
        f_ep = calcular_firmas_bloque(sub)
        filas_ep.append({"episodio_id": eid, "descripcion": desc, "inicio": ini, "fin": fin, **f_ep})
    df_ep = pd.DataFrame(filas_ep)
    df_ep.to_csv(DIR_OUT / "firmas_episodios_f8.csv", index=False)

    graficar(df, fdc_df, firmas_global)

    print("=== FIRMAS OBSERVADAS CUENCA FONCE (24027010, 1998-2022) ===")
    for k, val in firmas_global.items():
        print(f"  {k:26s}: {val}")
    print("\n=== FIRMAS OBSERVADAS EN LOS 3 EPISODIOS F8 (90 DIAS C/U) ===")
    print(df_ep[["episodio_id", "inicio", "fin", "p_total_mm", "etp_total_mm", "q_total_mm",
                 "coef_escorrentia_Q_P", "bfi_lyne_hollick", "Q95_entre_Q5", "S_FDC_ln"]].to_string(index=False))


if __name__ == "__main__":
    main()

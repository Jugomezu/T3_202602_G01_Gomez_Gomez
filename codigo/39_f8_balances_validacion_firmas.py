"""Cierre de F8 (Seccion 7): balances cerrados por episodio, series de validacion (2011-2022) y firmas.

Entradas:
  resultados/m4/parametros_m4b_lambda.csv               lambda* calibrado en V1 (= 2.1578), LP_i, FC_i
  resultados/forzantes_unidades/forzantes_diarias_unidades.csv
  resultados/forzantes_unidades/forzantes_diarias_cuenca_24027010.csv
  resultados/m2/calibracion_V1.csv
  resultados/m2/calibracion_NASH.csv

Salidas (resultados/f8/):
  balances_episodios_f8.csv                  balance cerrado (P, E, Q, dSM, dSUZ, dSLZ, dT, residuo_mm)
  series_validacion_2011_2022_f8.csv         series diarias 2011-2022 (SM/FC, SUZ, SLZ, q0, q1, q2, q_total)
  firmas_validacion_2011_2022_f8.csv         firmas en validacion (2011-2022): Obs vs M2, M4a, M4b(lambda*)
  fig_validacion_2011_2022_f8.png            resumen grafico de validacion (almacenamientos y componentes)
  fig_firmas_validacion_2011_2022_f8.png     FDC y firmas clave en validacion (2011-2022)

Uso:
  .venv/Scripts/python.exe codigo/39_f8_balances_validacion_firmas.py
"""
import importlib
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from forzantes import q_obs_mm

m4_mod = importlib.import_module("36_modelos_m4a_m4b")
f32 = importlib.import_module("35_firmas_observadas_f8")
m4_lam = importlib.import_module("38_m4b_calibracion_y_act4")

BLOQUE_B = m4_mod.BLOQUE_B
correr_unidad_con_paso_m2 = m4_mod.correr_unidad_con_paso_m2
correr_semidistribuido = m4_mod.correr_semidistribuido
leer_parametros_m2 = m4_mod.leer_parametros_m2
params_m4b_con_lambda = m4_lam.params_m4b_con_lambda
EPISODIOS_F8 = f32.EPISODIOS_F8
separar_flujo_base = f32.separar_flujo_base

RAIZ = Path(__file__).resolve().parent.parent
CSV_PAR_LAM = RAIZ / "resultados/m4/parametros_m4b_lambda.csv"
CSV_FORZ_U = RAIZ / "resultados/forzantes_unidades/forzantes_diarias_unidades.csv"
CSV_FORZ_C = RAIZ / "resultados/forzantes_unidades/forzantes_diarias_cuenca_24027010.csv"
CSV_CAL_V1 = RAIZ / "resultados/m2/calibracion_V1.csv"
CSV_CAL_NASH = RAIZ / "resultados/m2/calibracion_NASH.csv"
DIR_OUT = RAIZ / "resultados/f8"


def calcular_balances_episodios(series_modelos):
    """Calcula el balance de masa cerrado por episodio para M2_NASH, M4a_NASH y M4b_lambda_V1."""
    filas = []
    for ep_id, ep_nom, ini, fin in EPISODIOS_F8:
        for mod, (df, fc_ref) in series_modelos.items():
            sub = df.loc[ini:fin]
            p_sum = float(sub["P"].sum())
            e_sum = float(sub["E"].sum())
            q_sum = float(sub["q_total"].sum())
            d_sm = float(sub["SM"].iloc[-1] - sub["SM_ini"].iloc[0])
            d_suz = float(sub["U"].iloc[-1] - sub["U_ini"].iloc[0])
            d_slz = float(sub["L"].iloc[-1] - sub["L_ini"].iloc[0])
            d_t = float(sub["T"].iloc[-1] - sub["T_ini"].iloc[0])
            d_tot = d_sm + d_suz + d_slz + d_t
            residuo = p_sum - e_sum - q_sum - d_tot
            filas.append({
                "episodio_id": ep_id,
                "episodio": ep_nom,
                "inicio": ini,
                "fin": fin,
                "modelo": mod,
                "P_mm": round(p_sum, 3),
                "E_mm": round(e_sum, 3),
                "Q_mm": round(q_sum, 3),
                "dSM_mm": round(d_sm, 3),
                "dSUZ_mm": round(d_suz, 3),
                "dSLZ_mm": round(d_slz, 3),
                "dT_mm": round(d_t, 3),
                "dS_total_mm": round(d_tot, 3),
                "residuo_mm": residuo,
                "cierra": abs(residuo) < 1e-9,
                "SM_sobre_FC_ini": round(float(sub["SM_ini"].iloc[0] / fc_ref), 4),
                "SM_sobre_FC_fin": round(float(sub["SM"].iloc[-1] / fc_ref), 4),
            })
    df_bal = pd.DataFrame(filas)
    assert df_bal["cierra"].all(), "Algun episodio no cerro el balance de masa"
    df_bal.to_csv(DIR_OUT / "balances_episodios_f8.csv", index=False)
    return df_bal


def exportar_series_validacion(series_modelos, forz_c, q_obs):
    """Guarda serie diaria 2011-2022 de almacenamientos (SM/FC, SUZ, SLZ) y componentes (q0, q1, q2)."""
    ini, fin = BLOQUE_B
    idx = forz_c.loc[ini:fin].index
    df_out = pd.DataFrame({
        "fecha": idx.strftime("%Y-%m-%d"),
        "P_mm": np.round(forz_c.loc[idx, "p_mm"].values, 4),
        "ETp_mm": np.round(forz_c.loc[idx, "etp_mm"].values, 4),
        "q_obs_mm": np.round(q_obs.reindex(idx).values, 5),
    })
    for mod, (df_m, fc_ref) in series_modelos.items():
        s = df_m.loc[idx]
        df_out[f"{mod}_SM_sobre_FC"] = np.round(s["SM"].values / fc_ref, 5)
        df_out[f"{mod}_SUZ_mm"] = np.round(s["U"].values, 5)
        df_out[f"{mod}_SLZ_mm"] = np.round(s["L"].values, 5)
        df_out[f"{mod}_q0_mm"] = np.round(s["qr"].values, 5)
        df_out[f"{mod}_q1_mm"] = np.round(s["qr_t"].values, 5)
        df_out[f"{mod}_q2_mm"] = np.round(s["qb"].values, 5)
        df_out[f"{mod}_q_total_mm"] = np.round(s["q_total"].values, 5)
        df_out[f"{mod}_E_mm"] = np.round(s["E"].values, 5)
    df_out.to_csv(DIR_OUT / "series_validacion_2011_2022_f8.csv", index=False)
    return df_out


def firmas_serie(nombre, q_s, p_s, mask_valid):
    """Calcula firmas hidrologicas sobre dias validos (mask_valid) en validacion 2011-2022."""
    q_v = q_s[mask_valid].astype(float)
    p_v = p_s[mask_valid].astype(float)

    q_med = float(q_v.mean())
    q_p05 = float(np.percentile(q_v, 5))
    q_p33 = float(np.percentile(q_v, 67))  # superado 33% del tiempo
    q_p50 = float(np.percentile(q_v, 50))
    q_p66 = float(np.percentile(q_v, 34))  # superado 66% del tiempo
    q_p95 = float(np.percentile(q_v, 95))
    q_max = float(q_v.max())
    q_sobre_p = float(q_v.sum() / p_v.sum())

    s_fdc_ln = float((np.log(q_p33) - np.log(q_p66)) / (0.66 - 0.33))
    s_fdc_log10 = float((np.log10(q_p33) - np.log10(q_p66)) / (0.66 - 0.33))

    # BFI bajo filtro Lyne-Hollick estandar sobre tramos continuos validos
    qb_lh = separar_flujo_base(q_s.where(mask_valid))
    ok_qb = qb_lh.notna()
    bfi_lh = float(qb_lh[ok_qb].sum() / q_s[ok_qb].sum())

    # Autocorrelacion lag-1 (r1) sobre pares consecutivos validos (t, t+1)
    q_curr = q_s.where(mask_valid)
    q_next = q_curr.shift(-1)
    pares = q_curr.notna() & q_next.notna()
    r1 = float(np.corrcoef(q_curr[pares].values, q_next[pares].values)[0, 1])

    # Constante de recesion diaria k_rec = -ln(q_{t+1}/q_t) en dias secos consecutivos en recesion
    seco_rec = pares & (p_s == 0.0) & (p_s.shift(-1) == 0.0) & (q_next < q_curr) & (q_next > 0.0)
    k_rec = float(np.median(-np.log(q_next[seco_rec].values / q_curr[seco_rec].values)))

    return {
        "serie": nombre,
        "n_dias": int(mask_valid.sum()),
        "Q_medio_mm_d": round(q_med, 4),
        "Q_P05_mm_d": round(q_p05, 4),
        "Q_P50_mm_d": round(q_p50, 4),
        "Q_P95_mm_d": round(q_p95, 4),
        "Q_max_mm_d": round(q_max, 3),
        "Q_sobre_P": round(q_sobre_p, 4),
        "BFI_LH": round(bfi_lh, 4),
        "S_FDC_ln": round(s_fdc_ln, 4),
        "S_FDC_log10": round(s_fdc_log10, 4),
        "r1_lag1": round(r1, 4),
        "k_recesion_med_1_d": round(k_rec, 4),
    }


def graficar_validacion_y_firmas(series_modelos, forz_c, q_obs, df_firmas):
    """Genera figuras resumen de validacion (2011-2022) y firmas FDC en resultados/f8/."""
    plt.rcParams.update({"font.size": 9.2, "axes.grid": True, "grid.alpha": 0.25})
    ini, fin = BLOQUE_B

    # 1. Figura resumen de validacion: zoom 2015-10 a 2018-06 (incluye estiaje 2016 y transicion 2017)
    z0, z1 = "2015-10-01", "2018-06-30"
    q_z = q_obs.loc[z0:z1]
    fig, axes = plt.subplots(3, 1, figsize=(10.5, 7.8), dpi=160, sharex=True)

    axes[0].plot(q_z.index, q_z.values, color="black", linewidth=1.1, alpha=0.8, label="Q observado")
    colores = {"M2_NASH": "#386cb0", "M4a_NASH": "#1b9e77", "M4b_lambda_V1": "#d95f02"}
    for mod, (df_m, _) in series_modelos.items():
        s = df_m.loc[z0:z1]
        axes[0].plot(s.index, s["q_total"], color=colores[mod], linewidth=1.15, label=mod)
    axes[0].set_ylabel("q total (mm/d)")
    axes[0].set_title("Validacion F8 (zoom 2015-2018): caudal, saturacion del suelo SM/FC y tanque lento SLZ")
    axes[0].legend(loc="upper right", ncol=4, fontsize=8)

    for mod, (df_m, fc_ref) in series_modelos.items():
        s = df_m.loc[z0:z1]
        axes[1].plot(s.index, s["SM"] / fc_ref, color=colores[mod], linewidth=1.2, label=f"{mod} (FC={fc_ref:.1f} mm)")
        axes[2].plot(s.index, s["L"], color=colores[mod], linewidth=1.2, label=f"{mod} SLZ")
    axes[1].set_ylabel("SM / FC")
    axes[1].legend(loc="lower right", fontsize=8)
    axes[2].set_ylabel("SLZ = L (mm)")
    axes[2].set_xlabel("Fecha")
    axes[2].legend(loc="upper right", fontsize=8)

    fig.tight_layout()
    fig.savefig(DIR_OUT / "fig_validacion_2011_2022_f8.png")
    plt.close(fig)

    # 2. FDC en validacion (2011-2022) y barras de firmas clave
    q_b_obs = q_obs.loc[ini:fin]
    mask = q_b_obs.notna()
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.3), dpi=160)

    ax = axes[0]
    for nom, s_q, col, ls in [
        ("Observado", q_b_obs, "black", "-"),
        ("M2_NASH", series_modelos["M2_NASH"][0].loc[ini:fin, "q_total"], "#386cb0", "--"),
        ("M4a_NASH", series_modelos["M4a_NASH"][0].loc[ini:fin, "q_total"], "#1b9e77", "-."),
        ("M4b_lambda_V1", series_modelos["M4b_lambda_V1"][0].loc[ini:fin, "q_total"], "#d95f02", ":"),
    ]:
        vals = np.sort(s_q[mask].values)[::-1]
        exc = 100.0 * np.arange(1, len(vals) + 1) / (len(vals) + 1.0)
        ax.semilogy(exc, vals, color=col, linestyle=ls, linewidth=1.4, label=nom)
    ax.axvspan(33, 66, color="gray", alpha=0.12, label="Tramo S_FDC (33-66%)")
    ax.set_xlabel("Probabilidad de excedencia (%)")
    ax.set_ylabel("Caudal q (mm/d)")
    ax.set_title("FDC en validacion (2011-2022)")
    ax.legend(fontsize=8)

    ax = axes[1]
    x = np.arange(len(df_firmas))
    w = 0.25
    ax.bar(x - w, df_firmas["Q_sobre_P"], width=w, label="Q/P", color="#386cb0")
    ax.bar(x, df_firmas["BFI_LH"], width=w, label="BFI (Lyne-Hollick)", color="#1b9e77")
    ax.bar(x + w, df_firmas["r1_lag1"], width=w, label="r1 (lag-1)", color="#d95f02")
    ax.set_xticks(x)
    ax.set_xticklabels(df_firmas["serie"], rotation=15, fontsize=8.5)
    ax.set_ylim(0.4, 1.05)
    ax.set_title("Firmas clave en validacion (2011-2022)")
    ax.legend(fontsize=8)

    fig.tight_layout()
    fig.savefig(DIR_OUT / "fig_firmas_validacion_2011_2022_f8.png")
    plt.close(fig)


def main():
    DIR_OUT.mkdir(parents=True, exist_ok=True)
    df_par_lam = pd.read_csv(CSV_PAR_LAM)
    lam_opt = float(df_par_lam["lambda_opt_V1"].iloc[0])

    forz_u = pd.read_csv(CSV_FORZ_U, parse_dates=["fecha"])
    forz_c = pd.read_csv(CSV_FORZ_C, parse_dates=["fecha"]).set_index("fecha")
    q_obs = q_obs_mm().reindex(forz_c.index)

    par_v1, _ = leer_parametros_m2(CSV_CAL_V1)
    par_nash, nash_par = leer_parametros_m2(CSV_CAL_NASH)

    # Correr M2_NASH, M4a_NASH y M4b_lambda_V1
    df_m2, _ = correr_unidad_con_paso_m2(forz_c["p_mm"], forz_c["etp_mm"], par_nash, nash_par=nash_par)

    p_m4a = {str(uid): par_nash.copy() for uid in df_par_lam["unidad_id"]}
    df_m4a, _, _ = correr_semidistribuido(forz_u, df_par_lam, p_m4a, nash_par=nash_par)

    p_m4b_lam, fc_pond_lam, _ = params_m4b_con_lambda(df_par_lam, par_v1, lam_opt)
    df_m4b_lam, _, _ = correr_semidistribuido(forz_u, df_par_lam, p_m4b_lam, nash_par=None)

    series_modelos = {
        "M2_NASH": (df_m2, float(par_nash["FC"])),
        "M4a_NASH": (df_m4a, float(par_nash["FC"])),
        "M4b_lambda_V1": (df_m4b_lam, fc_pond_lam),
    }

    df_bal = calcular_balances_episodios(series_modelos)
    exportar_series_validacion(series_modelos, forz_c, q_obs)

    # Firmas en validacion B (2011-2022)
    ini, fin = BLOQUE_B
    p_b = forz_c.loc[ini:fin, "p_mm"]
    q_b_obs = q_obs.loc[ini:fin]
    mask = q_b_obs.notna()

    filas_firmas = [firmas_serie("Observado", q_b_obs, p_b, mask)]
    for mod, (df_m, _) in series_modelos.items():
        filas_firmas.append(firmas_serie(mod, df_m.loc[ini:fin, "q_total"], p_b, mask))
    df_firmas = pd.DataFrame(filas_firmas)
    df_firmas.to_csv(DIR_OUT / "firmas_validacion_2011_2022_f8.csv", index=False)

    graficar_validacion_y_firmas(series_modelos, forz_c, q_obs, df_firmas)

    print("=== BALANCES CERRADOS POR EPISODIO (F8) ===")
    print(df_bal.to_string(index=False))
    print("\n=== FIRMAS HIDROLOGICAS EN VALIDACION (2011-2022) ===")
    print(df_firmas.to_string(index=False))


if __name__ == "__main__":
    main()

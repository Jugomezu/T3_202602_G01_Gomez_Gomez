"""Actividad 4 (diagnostico espacial por unidad) y F8 (dinamica de almacenamientos en 3 episodios y firmas).

Entradas
  datos/tarea1/shp/unidades_fonce.geojson                 area_km2 y peso de las 6 unidades disjuntas
  resultados/m4/series_unidades_m4a_m4b.csv               series diarias por unidad de M4a y M4b
  resultados/m4/series_agregadas_m2_m4a_m4b.csv           series agregadas de M2, M4a y M4b en San Gil
  resultados/m1/m1_v1_diaria.csv                          serie diaria de M1_V1 (para contraste)
  resultados/forzantes_unidades/forzantes_diarias_cuenca_24027010.csv  P y ETp agregadas
  datos/camels_col/Hydromet_data_24027010.txt              Q observado (solo evaluacion, nunca en simulacion)

Salidas (resultados/f8/)
  actividad4_unidades_m4a_m4b.csv          contribucion espacial, rendimiento, E_i, qb/q y almacenamientos
  episodios_almacenamientos_f8.csv         estadisticos de SM, U, L y q en los 3 episodios de 90 dias
  firmas_simuladas_vs_observadas.csv       FDC, S_FDC, Q/P, BFI y Q95/Q5 en 1999-2022 (dias con Q valido)
  fig_actividad4_unidades.png              contraste espacial M4a_NASH vs M4b_V1 por unidad
  fig_episodios_almacenamientos_f8.png     evolucion diaria de q, SM, U y L en los 3 episodios
  fig_firmas_fdc_comparacion.png           FDC simuladas vs observada y barras de firmas clave

Uso, desde la carpeta de la entrega:
  python codigo/37_almacenamientos_firmas_f8.py
"""
import importlib
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from forzantes import q_obs_mm
from metricas import nse

f32 = importlib.import_module("35_firmas_observadas_f8")

RAIZ = Path(__file__).resolve().parent.parent
GEOJSON_UNIDADES = RAIZ / "datos/tarea1/shp/unidades_fonce.geojson"
CSV_SERIES_U = RAIZ / "resultados/m4/series_unidades_m4a_m4b.csv"
CSV_SERIES_AGG = RAIZ / "resultados/m4/series_agregadas_m2_m4a_m4b.csv"
CSV_M1 = RAIZ / "resultados/m1/m1_v1_diaria.csv"
CSV_FORZ_C = RAIZ / "resultados/forzantes_unidades/forzantes_diarias_cuenca_24027010.csv"
DIR_OUT = RAIZ / "resultados/f8"

EVAL_INI = "1999-01-01"
EVAL_FIN = "2022-12-31"
EPISODIOS_F8 = f32.EPISODIOS_F8


def diagnostico_actividad4(df_u, unidades_df):
    """Calcula contribucion al caudal, rendimiento especifico, E_i, qb/q y almacenamientos por unidad (1999-2022)."""
    u_eval = df_u[(df_u["fecha"] >= EVAL_INI) & (df_u["fecha"] <= EVAL_FIN)].copy()
    n_anos = (pd.Timestamp(EVAL_FIN) - pd.Timestamp(EVAL_INI)).days / 365.25
    meta_u = unidades_df.set_index("unidad_id")[["nombre", "area_km2", "peso"]]

    filas = []
    for mod in ["M4a_NASH", "M4b_V1", "M4b_NASH"]:
        sub_m = u_eval[u_eval["modelo"] == mod]
        # Caudal total agregado de este modelo (mm/dia) para calcular % de aporte por unidad.
        q_medios = sub_m.groupby("unidad_id")["q_total"].mean()
        q_cuenca_mm_d = float(sum(meta_u.loc[uid, "peso"] * q_medios[uid] for uid in meta_u.index))

        for uid in meta_u.index:
            s = sub_m[sub_m["unidad_id"] == uid]
            area = float(meta_u.loc[uid, "area_km2"])
            peso = float(meta_u.loc[uid, "peso"])
            q_med_mm_d = float(s["q_total"].mean())
            q_m3_s = q_med_mm_d * area / 86.4
            rend_l_s_km2 = q_med_mm_d * 1000.0 / 86.4
            aporte_pct = 100.0 * (peso * q_med_mm_d) / q_cuenca_mm_d

            filas.append({
                "modelo": mod,
                "unidad_id": uid,
                "nombre": str(meta_u.loc[uid, "nombre"]),
                "area_km2": round(area, 2),
                "peso_area": round(peso, 4),
                "P_mm_ano": round(float(s["P"].sum() / n_anos), 1),
                "E_mm_ano": round(float(s["E"].sum() / n_anos), 1),
                "q_mm_ano": round(float(s["q_total"].sum() / n_anos), 1),
                "X_mm_ano": round(float(s["X"].sum() / n_anos), 1),
                "q_aporte_m3_s": round(q_m3_s, 2),
                "rendimiento_L_s_km2": round(rend_l_s_km2, 2),
                "aporte_caudal_pct": round(aporte_pct, 2),
                "qb_sobre_q": round(float(s["qb"].sum() / s["q_total"].sum()), 4),
                "SM_medio_mm": round(float(s["SM"].mean()), 1),
                "U_medio_mm": round(float(s["U"].mean()), 2),
                "L_medio_mm": round(float(s["L"].mean()), 1),
            })

    df_act4 = pd.DataFrame(filas)
    df_act4.to_csv(DIR_OUT / "actividad4_unidades_m4a_m4b.csv", index=False)
    return df_act4


def analizar_episodios_almacenamientos(df_agg, df_m1, q_obs):
    """Extrae dinamica de SM, U, L (y S en M1) en los 3 episodios contrastantes de 90 dias."""
    modelos_hbv = ["M2_NASH", "M4a_NASH", "M4b_V1"]
    filas = []

    for eid, desc, ini, fin in EPISODIOS_F8:
        q_ep = q_obs.loc[ini:fin]
        p_ep = df_agg.loc[ini:fin, "M2_NASH_q_total"]  # solo para referencia de indice
        assert len(p_ep) == 90 and q_ep.notna().all()

        # M1_V1
        s_m1 = df_m1.loc[ini:fin]
        filas.append({
            "episodio_id": eid, "descripcion": desc, "modelo": "M1_V1",
            "NSE_ep": round(float(nse(s_m1["q"], q_ep)), 3),
            "q_obs_med": round(float(q_ep.mean()), 3),
            "q_sim_med": round(float(s_m1["q"].mean()), 3),
            "q_sim_max": round(float(s_m1["q"].max()), 3),
            "SM_o_S_min": round(float(s_m1["S"].min()), 1),
            "SM_o_S_med": round(float(s_m1["S"].mean()), 1),
            "SM_o_S_max": round(float(s_m1["S"].max()), 1),
            "U_min": np.nan, "U_med": np.nan, "U_max": np.nan,
            "L_min": np.nan, "L_med": np.nan, "L_max": np.nan,
        })

        for mod in modelos_hbv:
            q_s = df_agg.loc[ini:fin, f"{mod}_q_total"]
            sm_s = df_agg.loc[ini:fin, f"{mod}_SM"]
            u_s = df_agg.loc[ini:fin, f"{mod}_U"]
            l_s = df_agg.loc[ini:fin, f"{mod}_L"]
            filas.append({
                "episodio_id": eid, "descripcion": desc, "modelo": mod,
                "NSE_ep": round(float(nse(q_s, q_ep)), 3),
                "q_obs_med": round(float(q_ep.mean()), 3),
                "q_sim_med": round(float(q_s.mean()), 3),
                "q_sim_max": round(float(q_s.max()), 3),
                "SM_o_S_min": round(float(sm_s.min()), 1),
                "SM_o_S_med": round(float(sm_s.mean()), 1),
                "SM_o_S_max": round(float(sm_s.max()), 1),
                "U_min": round(float(u_s.min()), 2),
                "U_med": round(float(u_s.mean()), 2),
                "U_max": round(float(u_s.max()), 2),
                "L_min": round(float(l_s.min()), 1),
                "L_med": round(float(l_s.mean()), 1),
                "L_max": round(float(l_s.max()), 1),
            })

    df_ep = pd.DataFrame(filas)
    df_ep.to_csv(DIR_OUT / "episodios_almacenamientos_f8.csv", index=False)
    return df_ep


def firmas_serie(q_serie, p_serie):
    """Calcula firmas hidrologicas sobre los dias con Q observado valido (sin rellenar huecos)."""
    q_arr = q_serie.values
    p_arr = p_serie.values
    q5 = float(np.percentile(q_arr, 5))
    q33 = float(np.percentile(q_arr, 67))
    q50 = float(np.percentile(q_arr, 50))
    q66 = float(np.percentile(q_arr, 34))
    q95 = float(np.percentile(q_arr, 95))
    s_fdc_ln = float((np.log(q33) - np.log(q66)) / (0.66 - 0.33))
    s_fdc_log10 = float((np.log10(q33) - np.log10(q66)) / (0.66 - 0.33))
    qb = f32.separar_flujo_base(q_serie)
    valid_qb = qb.dropna()
    bfi_lh = float(valid_qb.sum() / q_serie.loc[valid_qb.index].sum())
    return {
        "q_medio_mm_d": round(float(q_arr.mean()), 3),
        "coef_Q_P": round(float(q_arr.sum() / p_arr.sum()), 4),
        "bfi_lyne_hollick": round(bfi_lh, 4),
        "Q5_mm_d": round(q5, 3),
        "Q50_mm_d": round(q50, 3),
        "Q95_mm_d": round(q95, 3),
        "Q95_entre_Q5": round(float(q95 / q5), 2),
        "S_FDC_ln": round(s_fdc_ln, 4),
        "S_FDC_log10": round(s_fdc_log10, 4),
    }


def comparar_firmas(df_agg, df_m1, forz_c, q_obs):
    """Compara firmas hidrologicas simuladas vs observadas en 1999-2022 (dias con Q valido)."""
    idx_eval = df_agg.loc[EVAL_INI:EVAL_FIN].index
    q_ev = q_obs.reindex(idx_eval)
    dias_validos = q_ev.dropna().index
    p_ev = forz_c.reindex(dias_validos)["p_mm"]

    series = {
        "Observado": q_ev.loc[dias_validos],
        "M1_V1": df_m1.reindex(dias_validos)["q"],
        "M2_V1": df_agg.reindex(dias_validos)["M2_V1_q_total"],
        "M2_NASH": df_agg.reindex(dias_validos)["M2_NASH_q_total"],
        "M4a_NASH": df_agg.reindex(dias_validos)["M4a_NASH_q_total"],
        "M4b_V1": df_agg.reindex(dias_validos)["M4b_V1_q_total"],
        "M4b_NASH": df_agg.reindex(dias_validos)["M4b_NASH_q_total"],
    }

    filas = []
    for nom, s in series.items():
        # Para aplicar el filtro Lyne-Hollick con la misma mascara de tramos que el observado,
        # se reindexa a idx_eval dejando NaN en los mismos dias sin Q observado.
        s_con_mascara = pd.Series(np.nan, index=idx_eval, dtype=float)
        s_con_mascara.loc[dias_validos] = s.values
        qb_lh = f32.separar_flujo_base(s_con_mascara).dropna()
        f_met = firmas_serie(s, p_ev)
        f_met["bfi_lyne_hollick"] = round(float(qb_lh.sum() / s_con_mascara.loc[qb_lh.index].sum()), 4)

        if nom in ("M2_V1", "M2_NASH", "M4a_NASH", "M4b_V1", "M4b_NASH"):
            qb_int = df_agg.reindex(dias_validos)[f"{nom}_qb"].sum() / s.sum()
            f_met["bfi_interno_qb_q"] = round(float(qb_int), 4)
        else:
            f_met["bfi_interno_qb_q"] = np.nan

        filas.append({"modelo": nom, "n_dias": len(dias_validos), **f_met})

    df_firmas = pd.DataFrame(filas)
    df_firmas.to_csv(DIR_OUT / "firmas_simuladas_vs_observadas.csv", index=False)
    return df_firmas, series


def graficar(df_act4, df_agg, df_m1, forz_c, q_obs, df_firmas, series_fdc):
    """Genera las 3 figuras finales de Actividad 4 y F8 en resultados/f8/."""
    plt.rcParams.update({"font.size": 9.0, "axes.grid": True, "grid.alpha": 0.25})

    # 1. Actividad 4: rendimiento especifico y E_i por unidad (M4a_NASH vs M4b_V1)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.4), dpi=160)
    a4_a = df_act4[df_act4["modelo"] == "M4a_NASH"]
    a4_b = df_act4[df_act4["modelo"] == "M4b_V1"]
    x = np.arange(len(a4_a))
    w = 0.35
    axes[0].bar(x - w / 2, a4_a["rendimiento_L_s_km2"], width=w, label="M4a_NASH", color="#1b9e77")
    axes[0].bar(x + w / 2, a4_b["rendimiento_L_s_km2"], width=w, label="M4b sin escalar (FC = AWC)", color="#d95f02")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(a4_a["unidad_id"], rotation=20)
    axes[0].set_ylabel("Rendimiento especifico (L/s/km2)")
    axes[0].set_title("Actividad 4: rendimiento por unidad")
    axes[0].legend()

    axes[1].bar(x - w / 2, a4_a["E_mm_ano"], width=w, label="M4a_NASH", color="#1b9e77")
    axes[1].bar(x + w / 2, a4_b["E_mm_ano"], width=w, label="M4b sin escalar (FC = AWC)", color="#d95f02")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(a4_a["unidad_id"], rotation=20)
    axes[1].set_ylabel("ET real E_i (mm/ano)")
    axes[1].set_title("Actividad 4: evapotranspiracion real por unidad")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(DIR_OUT / "fig_actividad4_unidades.png")
    plt.close(fig)

    # 2. Dinamica de almacenamientos y caudales en los 3 episodios (3 cols x 4 filas)
    fig, axes = plt.subplots(4, 3, figsize=(13.5, 10.5), dpi=160, sharex="col")
    colores = {"M2_NASH": "#386cb0", "M4a_NASH": "#1b9e77", "M4b_V1": "#d95f02"}
    for col_idx, (_, titulo, ini, fin) in enumerate(EPISODIOS_F8):
        q_ep = q_obs.loc[ini:fin]
        p_ep = forz_c.loc[ini:fin, "p_mm"]
        ax_q = axes[0, col_idx]
        ax_q.plot(q_ep.index, q_ep.values, color="black", linewidth=1.3, label="Q_obs")
        for mod in ["M2_NASH", "M4a_NASH", "M4b_V1"]:
            ax_q.plot(df_agg.loc[ini:fin].index, df_agg.loc[ini:fin, f"{mod}_q_total"],
                      color=colores[mod], linewidth=1.1,
                      label="M4b sin escalar (FC = AWC)" if mod == "M4b_V1" else mod)  # no es M4b con lambda (script 38)
        ax_q.set_title(f"{titulo}\n({ini} a {fin})")
        ax_p = ax_q.twinx()
        ax_p.bar(p_ep.index, p_ep.values, color="steelblue", alpha=0.25, width=0.8)
        ax_p.set_ylim(max(60.0, float(p_ep.max()) * 2.5), 0.0)
        ax_p.grid(False)
        if col_idx == 0:
            ax_q.set_ylabel("q (mm/d)")
            ax_q.legend(fontsize=7.5, loc="upper left")
        if col_idx == 2:
            ax_p.set_ylabel("P (mm/d)")

        for fila_idx, (var, eti) in enumerate([("SM", "SM (mm)"), ("U", "U (mm)"), ("L", "L (mm)")], start=1):
            ax = axes[fila_idx, col_idx]
            for mod in ["M2_NASH", "M4a_NASH", "M4b_V1"]:
                ax.plot(df_agg.loc[ini:fin].index, df_agg.loc[ini:fin, f"{mod}_{var}"],
                        color=colores[mod], linewidth=1.2, label=mod)
            if col_idx == 0:
                ax.set_ylabel(eti)
            if fila_idx == 3:
                ax.tick_params(axis="x", rotation=25)

    fig.suptitle("Dinamica diaria de caudales y almacenamientos (SM, U, L) en los 3 episodios F8", y=1.01)
    fig.tight_layout()
    fig.savefig(DIR_OUT / "fig_episodios_almacenamientos_f8.png", bbox_inches="tight")
    plt.close(fig)

    # 3. FDC comparada y barras de firmas
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.6), dpi=160)
    estilos_fdc = {
        "Observado": ("black", "-", 2.0),
        "M1_V1": ("gray", ":", 1.3),
        "M2_NASH": ("#386cb0", "-", 1.5),
        "M4a_NASH": ("#1b9e77", "--", 1.5),
        "M4b_V1": ("#d95f02", "-.", 1.5),
    }
    for nom, (col, ls, lw) in estilos_fdc.items():
        vals = np.sort(series_fdc[nom].values)[::-1]
        exc = 100.0 * np.arange(1, len(vals) + 1) / (len(vals) + 1)
        axes[0].plot(exc, vals, color=col, linestyle=ls, linewidth=lw, label=nom)
    axes[0].set_yscale("log")
    axes[0].set_xlim(0, 100)
    axes[0].set_xlabel("Excedencia (%)")
    axes[0].set_ylabel("q (mm/dia)")
    axes[0].set_title("Curva de duracion (FDC) 1999-2022")
    axes[0].legend(fontsize=8)

    sub_f = df_firmas[df_firmas["modelo"].isin(["Observado", "M1_V1", "M2_NASH", "M4a_NASH", "M4b_V1"])]
    x = np.arange(len(sub_f))
    w = 0.25
    axes[1].bar(x - w, sub_f["bfi_lyne_hollick"], width=w, label="BFI (Lyne-Hollick)", color="#1b9e77")
    axes[1].bar(x, sub_f["S_FDC_ln"] / 3.0, width=w, label="S_FDC(ln) / 3", color="#386cb0")
    axes[1].bar(x + w, sub_f["Q95_entre_Q5"] / 10.0, width=w, label="(Q95/Q5) / 10", color="#d95f02")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(sub_f["modelo"], rotation=15)
    axes[1].set_title("Firmas normalizadas: simuladas vs observadas")
    axes[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(DIR_OUT / "fig_firmas_fdc_comparacion.png")
    plt.close(fig)


def main():
    DIR_OUT.mkdir(parents=True, exist_ok=True)
    unidades_df = gpd.read_file(GEOJSON_UNIDADES)
    df_u = pd.read_csv(CSV_SERIES_U)
    df_agg = pd.read_csv(CSV_SERIES_AGG, parse_dates=["fecha"]).set_index("fecha")
    df_m1 = pd.read_csv(CSV_M1, parse_dates=["fecha"]).set_index("fecha")
    forz_c = pd.read_csv(CSV_FORZ_C, parse_dates=["fecha"]).set_index("fecha")
    q_obs = q_obs_mm().reindex(df_agg.index)

    df_act4 = diagnostico_actividad4(df_u, unidades_df)
    df_ep = analizar_episodios_almacenamientos(df_agg, df_m1, q_obs)
    df_firmas, series_fdc = comparar_firmas(df_agg, df_m1, forz_c, q_obs)
    graficar(df_act4, df_agg, df_m1, forz_c, q_obs, df_firmas, series_fdc)

    print("=== ACTIVIDAD 4: DIAGNOSTICO POR UNIDAD (M4a_NASH vs M4b_V1) ===")
    cols_a4 = ["modelo", "unidad_id", "P_mm_ano", "E_mm_ano", "q_mm_ano",
               "rendimiento_L_s_km2", "aporte_caudal_pct", "qb_sobre_q", "SM_medio_mm", "L_medio_mm"]
    print(df_act4[df_act4["modelo"].isin(["M4a_NASH", "M4b_V1"])][cols_a4].to_string(index=False))

    print("\n=== F8: ALMACENAMIENTOS EN LOS 3 EPISODIOS DE 90 DIAS ===")
    print(df_ep[["episodio_id", "modelo", "NSE_ep", "q_obs_med", "q_sim_med",
                 "SM_o_S_min", "SM_o_S_med", "SM_o_S_max", "U_med", "L_min", "L_med", "L_max"]].to_string(index=False))

    print("\n=== F8: FIRMAS HIDROLOGICAS SIMULADAS VS OBSERVADAS (1999-2022) ===")
    print(df_firmas.to_string(index=False))


if __name__ == "__main__":
    main()

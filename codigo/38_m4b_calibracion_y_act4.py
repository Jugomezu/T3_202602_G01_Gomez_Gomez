"""Parte 2: Calibracion de lambda en M4b (Seccion 6.4) y comparacion controlada Act. 4 (Seccion 6.0A).

1. Calibracion de M4b en V1 (1999-2010) con FC_i = lambda * AWC_i (lambda global calibrable)
   y contraste en validacion B (2011-2022) frente a:
   - M4a_V1 (forzantes espaciales, FC = 800.0 mm y LP = 0.7509 homogeneos de M2_V1)
   - M4b_V1 sin escalar (lambda = 1.0, FC_i = AWC_200cm_i, LP_i MapBiomas)
   - M4b_lambda_hom_FC (version homogenea con FC_hom = sum((A_i/A) * FC_i) y LP_i espacial)
   - M4b_lambda_hom_FCLP (version homogenea con FC_hom y LP_hom = sum((A_i/A) * LP_i))

2. Actividad 4 (Seccion 6.0A, Act. 4): Comparacion controlada con paso_m2 de dos parametrizaciones
   fisicamente motivadas:
   - Andisol profundo de cabecera (inspirado en 24027030 Pienta: FC = 450 mm, PERC = 4.5 mm/d)
   - Suelo arcilloso/somero de intercuenca baja (inspirado en 24027070_int/24027010_int: FC = 190 mm, PERC = 1.5 mm/d)
   bajo identica lluvia P(t), ETp(t) y saturacion inicial SM0/FC = 0.50, perturbando
   individualmente (uno a la vez, OAT) FC y PERC.

Salidas:
  resultados/m4/parametros_m4b_lambda.csv
  resultados/m4/comparacion_m4b_lambda_vs_m4a_hom.csv
  resultados/m4/barrido_lambda_m4b.csv
  resultados/m4/fig_m4b_lambda_calibracion.png
  resultados/actividad4/comparacion_act4_suelos_y_oat.csv
  resultados/actividad4/series_act4_suelos_controlados.csv
  resultados/actividad4/fig_act4_suelos_hidrogramas_sm.png
  resultados/actividad4/fig_act4_perturbacion_oat_fc_perc.png

Uso:
  .venv/Scripts/python.exe codigo/38_m4b_calibracion_y_act4.py
"""
import importlib
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar

from balance import residuo_diario, resumen as resumen_balance
from forzantes import q_obs_mm
from metricas import metricas_todas
from modelo_m2 import simular_m2

m4_mod = importlib.import_module("36_modelos_m4a_m4b")
BLOQUE_A = m4_mod.BLOQUE_A
BLOQUE_B = m4_mod.BLOQUE_B
correr_semidistribuido = m4_mod.correr_semidistribuido
evaluar_experimento = m4_mod.evaluar_experimento
leer_parametros_m2 = m4_mod.leer_parametros_m2

RAIZ = Path(__file__).resolve().parent.parent
CSV_COB = RAIZ / "resultados/m4/coberturas_mapbiomas_unidades.csv"
CSV_FORZ_U = RAIZ / "resultados/forzantes_unidades/forzantes_diarias_unidades.csv"
CSV_FORZ_C = RAIZ / "resultados/forzantes_unidades/forzantes_diarias_cuenca_24027010.csv"
CSV_CAL_V1 = RAIZ / "resultados/m2/calibracion_V1.csv"
DIR_M4 = RAIZ / "resultados/m4"
DIR_ACT4 = RAIZ / "resultados/actividad4"


def params_m4b_con_lambda(df_cob, par_base, lam, fc_hom=False, lp_hom=False):
    """Construye diccionario de parametros por unidad para M4b con factor de escala lambda."""
    fc_prom = float(np.sum(df_cob["peso"] * (lam * df_cob["FC_awc200cm_mm"])))
    lp_prom = float(np.sum(df_cob["peso"] * df_cob["LP_m4b"]))
    p_u = {}
    for _, r in df_cob.iterrows():
        par_i = par_base.copy()
        par_i["FC"] = fc_prom if fc_hom else float(lam * r["FC_awc200cm_mm"])
        par_i["LP"] = lp_prom if lp_hom else float(r["LP_m4b"])
        p_u[str(r["unidad_id"])] = par_i
    return p_u, fc_prom, lp_prom


def parte_calibracion_m4b_lambda(df_cob, forz_u, q_obs, par_v1):
    """Calibra lambda global en V1 (1999-2010) y contrasta en B frente a M4a y version homogenea."""
    DIR_M4.mkdir(parents=True, exist_ok=True)

    def objetivo_v1(lam):
        p_u, _, _ = params_m4b_con_lambda(df_cob, par_v1, float(lam))
        df_agg, _, _ = correr_semidistribuido(forz_u, df_cob, p_u, nash_par=None)
        m_a = metricas_todas(
            df_agg.loc[BLOQUE_A[0]:BLOQUE_A[1], "q_total"],
            q_obs.loc[BLOQUE_A[0]:BLOQUE_A[1]],
        )
        return -float(m_a["NSE"])

    opt = minimize_scalar(objetivo_v1, bounds=(0.5, 6.0), method="bounded", options={"xatol": 1e-3})
    lam_opt = float(opt.x)

    # Barrido diagnostico de lambda
    lambdas_grid = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, lam_opt, 4.0, 4.5, 5.0]
    lambdas_grid = sorted(set(round(x, 4) for x in lambdas_grid))
    filas_barrido = []
    for lam in lambdas_grid:
        p_u, fc_prom, _ = params_m4b_con_lambda(df_cob, par_v1, lam)
        df_agg, _, bal = correr_semidistribuido(forz_u, df_cob, p_u, nash_par=None)
        ev = evaluar_experimento(f"lam_{lam:.4f}", df_agg, bal, q_obs)
        ev["lambda"] = lam
        ev["FC_ponderado_mm"] = round(fc_prom, 2)
        filas_barrido.append(ev)
    df_barrido = pd.DataFrame(filas_barrido)
    df_barrido.to_csv(DIR_M4 / "barrido_lambda_m4b.csv", index=False)

    # Experimentos de contraste: M4a_V1, M4b_V1 (lam=1), M4b_lambda_V1, M4b_lambda_hom_FC, M4b_lambda_hom_FCLP
    experimentos = []

    p_m4a = {str(uid): par_v1.copy() for uid in df_cob["unidad_id"]}
    df_m4a, _, bal_m4a = correr_semidistribuido(forz_u, df_cob, p_m4a, nash_par=None)
    ev_m4a = evaluar_experimento("M4a_V1", df_m4a, bal_m4a, q_obs)
    ev_m4a.update({"lambda": np.nan, "FC_ponderado_mm": round(par_v1["FC"], 2), "LP_ponderado": round(par_v1["LP"], 4)})
    experimentos.append(ev_m4a)

    for nombre, lam, fc_h, lp_h in [
        ("M4b_V1_sin_escalar", 1.0, False, False),
        ("M4b_lambda_V1", lam_opt, False, False),
        ("M4b_lambda_hom_FC", lam_opt, True, False),
        ("M4b_lambda_hom_FCLP", lam_opt, True, True),
    ]:
        p_u, fc_prom, lp_prom = params_m4b_con_lambda(df_cob, par_v1, lam, fc_hom=fc_h, lp_hom=lp_h)
        df_agg, _, bal = correr_semidistribuido(forz_u, df_cob, p_u, nash_par=None)
        ev = evaluar_experimento(nombre, df_agg, bal, q_obs)
        ev.update({"lambda": round(lam, 4), "FC_ponderado_mm": round(fc_prom, 2), "LP_ponderado": round(lp_prom, 4)})
        experimentos.append(ev)

    df_comp = pd.DataFrame(experimentos)
    df_comp.to_csv(DIR_M4 / "comparacion_m4b_lambda_vs_m4a_hom.csv", index=False)

    # Guardar tabla de parametros por unidad con lambda optimo
    df_par = df_cob[["unidad_id", "nombre", "area_km2", "peso", "LP_m4b", "FC_awc200cm_mm"]].copy()
    df_par["lambda_opt_V1"] = round(lam_opt, 4)
    df_par["FC_m4b_lambda_mm"] = np.round(lam_opt * df_par["FC_awc200cm_mm"], 2)
    df_par["FC_hom_mm"] = round(float(np.sum(df_par["peso"] * df_par["FC_m4b_lambda_mm"])), 2)
    df_par.to_csv(DIR_M4 / "parametros_m4b_lambda.csv", index=False)

    # Figura de calibracion y contraste
    plt.rcParams.update({"font.size": 9.5, "axes.grid": True, "grid.alpha": 0.25})
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=160)

    ax = axes[0]
    ax.plot(df_barrido["lambda"], df_barrido["A_NSE"], "o-", color="#386cb0", label="NSE Calibracion A (1999-2010)")
    ax.plot(df_barrido["lambda"], df_barrido["B_NSE"], "s--", color="#1b9e77", label="NSE Validacion B (2011-2022)")
    ax.plot(df_barrido["lambda"], df_barrido["B_logNSE"], "^:", color="#d95f02", label="logNSE Validacion B")
    ax.axvline(lam_opt, color="black", linestyle="--", linewidth=1.0, label=f"lambda* = {lam_opt:.3f}")
    ax.set_xlabel("Factor de escala global lambda (FC_i = lambda * AWC_i)")
    ax.set_ylabel("Metrica de ajuste")
    ax.set_title("Sensibilidad y calibracion V1 de lambda en M4b")
    ax.legend(fontsize=8)

    ax = axes[1]
    x = np.arange(len(df_comp))
    w = 0.25
    ax.bar(x - w, df_comp["B_NSE"], width=w, label="NSE (B)", color="#386cb0")
    ax.bar(x, df_comp["B_logNSE"], width=w, label="logNSE (B)", color="#1b9e77")
    ax.bar(x + w, df_comp["B_KGE"], width=w, label="KGE (B)", color="#d95f02")
    ax.set_xticks(x)
    ax.set_xticklabels(df_comp["modelo"], rotation=18, ha="right", fontsize=8)
    ax.set_ylim(0.50, 0.80)
    ax.set_ylabel("Metrica en validacion B (2011-2022)")
    ax.set_title("Contraste B: M4a vs M4b(lambda) vs Homogeneo")
    ax.legend(fontsize=8)

    fig.tight_layout()
    fig.savefig(DIR_M4 / "fig_m4b_lambda_calibracion.png")
    plt.close(fig)

    return lam_opt, df_comp, df_par


def correr_controlado_paso_m2(P_s, ETp_s, par, sm_frac_ini=0.50):
    """Corre paso_m2 con SM0/FC fijo y verifica cierre estricto de balance de masa."""
    sm0 = sm_frac_ini * par["FC"]
    df = simular_m2(P_s, ETp_s, par, SM0=sm0, U0=0.0, L0=0.0)
    s_ini = df["SM_ini"] + df["U_ini"] + df["L_ini"]
    s_fin = df["SM"] + df["U"] + df["L"]
    res = residuo_diario([df["P"].values], [df["E"].values, df["q"].values], s_ini.values, s_fin.values)
    bal = resumen_balance(res)
    assert bal["cierra"], f"Balance Act. 4 no cierra: {bal['max_abs_mm']}"
    return df, bal


def resumir_act4(nombre, grupo, df, bal, par):
    """Resume indicadores hidrologicos para la comparacion controlada de la Actividad 4."""
    n_anos = len(df) / 365.25
    q = df["q"].values
    p_tot = float(df["P"].sum())
    q_tot = float(df["q"].sum())
    q95 = float(np.percentile(q, 95))
    q05 = float(np.percentile(q, 5))
    return {
        "escenario": nombre,
        "grupo": grupo,
        "FC_mm": par["FC"],
        "PERC_mm_d": par["PERC"],
        "Q_mm_ano": round(q_tot / n_anos, 1),
        "E_mm_ano": round(float(df["E"].sum()) / n_anos, 1),
        "X_mm_ano": round(float(df["X"].sum()) / n_anos, 1),
        "Q_sobre_P": round(q_tot / p_tot, 4),
        "qb_sobre_q": round(float(df["qb"].sum()) / q_tot, 4),
        "q_max_mm_d": round(float(np.max(q)), 2),
        "q_p95_mm_d": round(q95, 3),
        "q_p05_mm_d": round(q05, 3),
        "q95_sobre_q5": round(q95 / max(q05, 1e-6), 2),
        "CV_q": round(float(np.std(q) / np.mean(q)), 4),
        "SM_medio_mm": round(float(df["SM"].mean()), 1),
        "SM_sobre_FC_medio": round(float((df["SM"] / par["FC"]).mean()), 4),
        "residuo_max_abs_mm": bal["max_abs_mm"],
        "cierra_balance": bal["cierra"],
    }


def parte_actividad4_controlada(forz_c, par_v1):
    """Actividad 4 (Seccion 6.0A): comparacion controlada de dos suelos y perturbacion OAT de FC y PERC."""
    DIR_ACT4.mkdir(parents=True, exist_ok=True)
    P_s = forz_c["p_mm"]
    ETp_s = forz_c["etp_mm"]

    # Parametros base compartidos (identicos en todos los escenarios de Act. 4)
    base = {
        "beta": par_v1["beta"],
        "LP": par_v1["LP"],
        "k1": par_v1["k1"],
        "k2": par_v1["k2"],
    }

    # Dos parametrizaciones fisicamente motivadas:
    # 1. Andisol profundo de cabecera (mayor almacenamiento efectivo FC y mayor percolacion profunda PERC)
    # 2. Suelo arcilloso/somero de intercuenca baja (menor FC y menor PERC)
    suelos_ref = [
        ("Andisol_profundo_cabecera", "suelo_ref", {**base, "FC": 450.0, "PERC": 4.5}),
        ("Arcilloso_somero_intercuenca", "suelo_ref", {**base, "FC": 190.0, "PERC": 1.5}),
    ]

    # Perturbacion individual (OAT) desde un punto medio (FC = 320 mm, PERC = 3.0 mm/d)
    fc_oat = [150.0, 220.0, 320.0, 450.0, 650.0]
    perc_oat = [0.5, 1.5, 3.0, 4.5, 6.0]

    filas_resumen = []
    series_dict = {}

    for nom, grp, par in suelos_ref:
        df, bal = correr_controlado_paso_m2(P_s, ETp_s, par, sm_frac_ini=0.50)
        filas_resumen.append(resumir_act4(nom, grp, df, bal, par))
        series_dict[nom] = df

    for fc_val in fc_oat:
        nom = f"OAT_FC_{int(fc_val)}"
        par = {**base, "FC": fc_val, "PERC": 3.0}
        df, bal = correr_controlado_paso_m2(P_s, ETp_s, par, sm_frac_ini=0.50)
        filas_resumen.append(resumir_act4(nom, "OAT_FC", df, bal, par))
        if fc_val in (150.0, 650.0):
            series_dict[nom] = df

    for perc_val in perc_oat:
        nom = f"OAT_PERC_{perc_val:.1f}"
        par = {**base, "FC": 320.0, "PERC": perc_val}
        df, bal = correr_controlado_paso_m2(P_s, ETp_s, par, sm_frac_ini=0.50)
        filas_resumen.append(resumir_act4(nom, "OAT_PERC", df, bal, par))
        if perc_val in (0.5, 6.0):
            series_dict[nom] = df

    df_res = pd.DataFrame(filas_resumen)
    df_res.to_csv(DIR_ACT4 / "comparacion_act4_suelos_y_oat.csv", index=False)

    # Guardar series diarias de los 2 suelos de referencia y extremos OAT
    df_ser = pd.DataFrame({"fecha": forz_c.index.strftime("%Y-%m-%d"), "P": P_s.values, "ETp": ETp_s.values})
    for nom, df_s in series_dict.items():
        for col in ["q", "qr", "qb", "E", "SM", "X", "D"]:
            df_ser[f"{nom}_{col}"] = np.round(df_s[col].values, 5)
        fc_val = 450.0 if "Andisol" in nom else (190.0 if "Arcilloso" in nom else (150.0 if "150" in nom else (650.0 if "650" in nom else 320.0)))
        df_ser[f"{nom}_SM_sobre_FC"] = np.round(df_s["SM"].values / fc_val, 5)
    df_ser.to_csv(DIR_ACT4 / "series_act4_suelos_controlados.csv", index=False)

    # Figura 1: Hidrograma y SM/FC en zoom 2016-2018 (estiaje 2016 + transicion 2017)
    plt.rcParams.update({"font.size": 9.5, "axes.grid": True, "grid.alpha": 0.25})
    ini, fin = "2016-01-01", "2018-06-30"
    df_and = series_dict["Andisol_profundo_cabecera"].loc[ini:fin]
    df_arc = series_dict["Arcilloso_somero_intercuenca"].loc[ini:fin]

    fig, axes = plt.subplots(2, 1, figsize=(10.0, 6.0), dpi=160, sharex=True)
    axes[0].plot(df_arc.index, df_arc["q"], color="#d95f02", linewidth=1.1, alpha=0.85, label="Arcilloso/somero (FC=190, PERC=1.5)")
    axes[0].plot(df_and.index, df_and["q"], color="#1b9e77", linewidth=1.3, label="Andisol profundo (FC=450, PERC=4.5)")
    axes[0].set_ylabel("Caudal especifico q (mm/d)")
    axes[0].set_title("Actividad 4: Comparacion controlada con paso_m2 (misma P, ETp y SM0/FC = 0.50)")
    axes[0].legend(loc="upper right")

    axes[1].plot(df_arc.index, df_arc["SM"] / 190.0, color="#d95f02", linewidth=1.1, alpha=0.85, label="Arcilloso/somero SM/FC")
    axes[1].plot(df_and.index, df_and["SM"] / 450.0, color="#1b9e77", linewidth=1.3, label="Andisol profundo SM/FC")
    axes[1].set_ylabel("Saturacion relativa SM / FC")
    axes[1].set_xlabel("Fecha (zoom 2016-2018)")
    axes[1].legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(DIR_ACT4 / "fig_act4_suelos_hidrogramas_sm.png")
    plt.close(fig)

    # Figura 2: Sensibilidad individual OAT de FC y PERC
    df_fc = df_res[df_res["grupo"] == "OAT_FC"]
    df_perc = df_res[df_res["grupo"] == "OAT_PERC"]

    fig, axes = plt.subplots(2, 2, figsize=(10.0, 6.2), dpi=160)
    axes[0, 0].plot(df_fc["FC_mm"], df_fc["Q_sobre_P"], "o-", color="#386cb0", label="Q/P")
    axes[0, 0].plot(df_fc["FC_mm"], df_fc["qb_sobre_q"], "s--", color="#1b9e77", label="qb/q")
    axes[0, 0].set_title("Perturbacion OAT de FC (PERC = 3.0 mm/d)")
    axes[0, 0].set_ylabel("Fraccion adimensional")
    axes[0, 0].legend(fontsize=8)

    axes[0, 1].plot(df_perc["PERC_mm_d"], df_perc["Q_sobre_P"], "o-", color="#386cb0", label="Q/P")
    axes[0, 1].plot(df_perc["PERC_mm_d"], df_perc["qb_sobre_q"], "s--", color="#1b9e77", label="qb/q")
    axes[0, 1].set_title("Perturbacion OAT de PERC (FC = 320 mm)")
    axes[0, 1].legend(fontsize=8)

    axes[1, 0].plot(df_fc["FC_mm"], df_fc["q_p95_mm_d"], "o-", color="#d95f02", label="q_95 (picos)")
    axes[1, 0].plot(df_fc["FC_mm"], df_fc["q_p05_mm_d"], "s--", color="#7570b3", label="q_5 (estiaje)")
    axes[1, 0].set_xlabel("FC (mm)")
    axes[1, 0].set_ylabel("Caudal (mm/d)")
    axes[1, 0].legend(fontsize=8)

    axes[1, 1].plot(df_perc["PERC_mm_d"], df_perc["q_p95_mm_d"], "o-", color="#d95f02", label="q_95 (picos)")
    axes[1, 1].plot(df_perc["PERC_mm_d"], df_perc["q_p05_mm_d"], "s--", color="#7570b3", label="q_5 (estiaje)")
    axes[1, 1].set_xlabel("PERC (mm/d)")
    axes[1, 1].legend(fontsize=8)

    fig.tight_layout()
    fig.savefig(DIR_ACT4 / "fig_act4_perturbacion_oat_fc_perc.png")
    plt.close(fig)

    return df_res


def main():
    df_cob = pd.read_csv(CSV_COB)
    forz_u = pd.read_csv(CSV_FORZ_U, parse_dates=["fecha"])
    forz_c = pd.read_csv(CSV_FORZ_C, parse_dates=["fecha"]).set_index("fecha")
    q_obs = q_obs_mm().reindex(forz_c.index)
    par_v1, _ = leer_parametros_m2(CSV_CAL_V1)

    lam_opt, df_comp, _ = parte_calibracion_m4b_lambda(df_cob, forz_u, q_obs, par_v1)
    df_act4 = parte_actividad4_controlada(forz_c, par_v1)

    print(f"=== CALIBRACION M4b EN V1 (1999-2010): lambda* = {lam_opt:.4f} ===")
    print(df_comp.to_string(index=False))
    print("\n=== ACTIVIDAD 4: COMPARACION CONTROLADA CON paso_m2 Y PERTURBACION OAT ===")
    print(df_act4.to_string(index=False))


if __name__ == "__main__":
    main()

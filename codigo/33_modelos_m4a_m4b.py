"""Simulacion semidistribuida M4a y M4b (con y sin cascada de Nash) reutilizando exactamente paso_m2.

Entradas (ninguna funcion de simulacion usa ni inicializa con caudales observados)
  datos/tarea1/shp/unidades_fonce.geojson                 6 unidades disjuntas (2 098.85 km2)
  datos/mapbiomas/colombia_coverage_2022_fonce.tif        coberturas MapBiomas 2022 (para LP_i en M4b)
  resultados/suelos/suelos_unidades_fonce.csv             AWC_200cm por unidad (para FC_i en M4b)
  resultados/forzantes_unidades/forzantes_diarias_unidades.csv          P_i(t), ETp_i(t) por unidad
  resultados/forzantes_unidades/forzantes_diarias_cuenca_24027010.csv   P(t), ETp(t) agregadas
  resultados/m2/calibracion_V1.csv                        parametros calibrados M2 base (sin Nash)
  resultados/m2/calibracion_NASH.csv                      parametros calibrados M2 + Nash

Salidas (resultados/m4/)
  coberturas_mapbiomas_unidades.csv    fracciones de cobertura por unidad, LP_i y FC_i (M4b)
  comparacion_m2_m4a_m4b.csv           metricas A (1999-2010) y B (2011-2022) y cierre de balance
  series_agregadas_m2_m4a_m4b.csv      series diarias en San Gil de los 6 experimentos
  series_unidades_m4a_m4b.csv          series diarias por unidad de M4a y M4b (base para F8)
  fig_hidrogramas_m2_m4a_m4b.png       hidrogramas en validacion B (zoom 2016-2018)
  fig_dispersion_m2_m4a_m4b.png        dispersion q_sim vs q_obs en validacion B
  fig_metricas_m2_m4a_m4b.png          comparacion de NSE, logNSE y KGE en A y B

Uso, desde la carpeta de la entrega:
  python codigo/33_modelos_m4a_m4b.py
"""
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from rasterio.mask import mask

from balance import residuo_diario, resumen as resumen_balance
from forzantes import q_obs_mm
from metricas import metricas_todas
from modelo_m2 import PARAMETROS, paso_m2
from nash import pesos_nash, transitar

RAIZ = Path(__file__).resolve().parent.parent
GEOJSON_UNIDADES = RAIZ / "datos/tarea1/shp/unidades_fonce.geojson"
TIF_MAPBIOMAS = RAIZ / "datos/mapbiomas/colombia_coverage_2022_fonce.tif"
CSV_SUELOS = RAIZ / "resultados/suelos/suelos_unidades_fonce.csv"
CSV_FORZ_U = RAIZ / "resultados/forzantes_unidades/forzantes_diarias_unidades.csv"
CSV_FORZ_C = RAIZ / "resultados/forzantes_unidades/forzantes_diarias_cuenca_24027010.csv"
CSV_CAL_V1 = RAIZ / "resultados/m2/calibracion_V1.csv"
CSV_CAL_NASH = RAIZ / "resultados/m2/calibracion_NASH.csv"
DIR_OUT = RAIZ / "resultados/m4"

BLOQUE_A = ("1999-01-01", "2010-12-31")
BLOQUE_B = ("2011-01-01", "2022-12-31")

# Asignacion fisica a priori de LP segun grupo de cobertura MapBiomas Colombia 2022:
# menor LP = vegetacion de raices profundas / cobertura densa que sostiene ETa hasta suelos mas secos;
# mayor LP = pastos someros o areas sin vegetacion donde el estres hidrico frena antes la ET.
LP_POR_CLASE = {
    3: 0.45,   # Bosque natural
    9: 0.45,   # Silvicultura / plantacion forestal
    11: 0.55,  # Humedal
    13: 0.55,  # Arbustal / otra formacion natural no forestal
    81: 0.55,  # Herbazal / paramo
    82: 0.55,  # Vegetacion altoandina / paramo
    21: 0.70,  # Mosaico de agricultura y pastos
    23: 0.90,  # Area sin vegetacion (arenal)
    24: 0.90,  # Infraestructura urbana
    25: 0.90,  # Otra area sin vegetacion
    30: 0.90,  # Mineria
    68: 0.90,  # Afloramiento rocoso
    33: 0.10,  # Cuerpo de agua (evaporacion libre)
}


def extraer_mapbiomas_y_parametros_m4b():
    """Extrae coberturas MapBiomas 2022 por unidad, calcula LP_i a priori y asigna FC_i = AWC_200cm."""
    unidades = gpd.read_file(GEOJSON_UNIDADES).to_crs("EPSG:4326")
    suelos = pd.read_csv(CSV_SUELOS).set_index("unidad_id")

    filas = []
    with rasterio.open(TIF_MAPBIOMAS) as src:
        nodata = src.nodata
        for _, u in unidades.iterrows():
            uid = str(u["unidad_id"])
            rec, _ = mask(src, [u.geometry], crop=True, nodata=nodata, filled=True)
            arr = rec[0]
            valid = arr[arr != nodata]
            tot = int(valid.size)
            vals, counts = np.unique(valid, return_counts=True)
            conteo = {int(v): int(c) for v, c in zip(vals, counts)}

            # Comprobar que todas las clases presentes tienen asignacion fisica explicita.
            faltantes = [c for c in conteo if c not in LP_POR_CLASE]
            assert not faltantes, f"Clases MapBiomas sin mapeo LP: {faltantes}"

            lp_i = sum((c / tot) * LP_POR_CLASE[v] for v, c in conteo.items())
            f_bosque = 100.0 * sum(conteo.get(k, 0) for k in (3, 9)) / tot
            f_paramo_arb = 100.0 * sum(conteo.get(k, 0) for k in (11, 13, 81, 82)) / tot
            f_agro_pasto = 100.0 * conteo.get(21, 0) / tot
            f_sin_veg_agua = 100.0 * sum(conteo.get(k, 0) for k in (23, 24, 25, 30, 33, 68)) / tot

            filas.append({
                "unidad_id": uid,
                "nombre": u["nombre"],
                "area_km2": float(u["area_km2"]),
                "peso": float(u["peso"]),
                "bosque_pct": round(f_bosque, 2),
                "paramo_arbustal_pct": round(f_paramo_arb, 2),
                "mosaico_agro_pasto_pct": round(f_agro_pasto, 2),
                "urbano_sinveg_agua_pct": round(f_sin_veg_agua, 2),
                "LP_m4b": round(lp_i, 4),
                "FC_awc200cm_mm": float(suelos.loc[uid, "awc_200cm_mm"]),
            })

    df_cob = pd.DataFrame(filas)
    df_cob.to_csv(DIR_OUT / "coberturas_mapbiomas_unidades.csv", index=False)
    return df_cob


def leer_parametros_m2(ruta_csv):
    """Lee un archivo de calibracion de M2 (calibracion_V1.csv o calibracion_NASH.csv)."""
    s = pd.read_csv(ruta_csv, index_col=0)["valor"]
    par = {k: float(s[k]) for k in PARAMETROS}
    nash_par = None
    if "n_nash" in s.index:
        nash_par = (float(s["n_nash"]), float(s["k_nash"]))
    return par, nash_par


def correr_unidad_con_paso_m2(P_serie, ETp_serie, par, nash_par=None):
    """Ejecuta dia a dia exactamente paso_m2 (sin usar Q_obs) y opcionalmente transita qr con Nash."""
    n_dias = len(P_serie)
    sm, u, l = 0.0, 0.0, 0.0
    filas = []
    for fecha, p_val, etp_val in zip(P_serie.index, P_serie.values, ETp_serie.values):
        dia = paso_m2(sm, u, l, float(p_val), float(etp_val), **par)
        filas.append({
            "fecha": fecha,
            "SM_ini": sm, "U_ini": u, "L_ini": l,
            "P": float(p_val), "ETp": float(etp_val),
            **dia,
        })
        sm, u, l = dia["SM"], dia["U"], dia["L"]

    df = pd.DataFrame(filas).set_index("fecha")
    if nash_par is not None:
        w = pesos_nash(nash_par[0], nash_par[1])
        df["qr_t"], df["T"] = transitar(df["qr"].values, w)
        df["T_ini"] = np.r_[0.0, df["T"].values[:-1]]
        df["q_total"] = df["qr_t"] + df["qb"]
    else:
        df["qr_t"] = df["qr"]
        df["T"] = 0.0
        df["T_ini"] = 0.0
        df["q_total"] = df["q"]

    # Verificacion estricta de balance de masa en la unidad.
    s_ini = df["SM_ini"] + df["U_ini"] + df["L_ini"] + df["T_ini"]
    s_fin = df["SM"] + df["U"] + df["L"] + df["T"]
    res = residuo_diario([df["P"].values], [df["E"].values, df["q_total"].values], s_ini.values, s_fin.values)
    bal = resumen_balance(res)
    assert bal["cierra"], f"Balance no cierra: max_abs={bal['max_abs_mm']}"
    return df, bal


def correr_semidistribuido(forz_u, unidades_df, params_por_unidad, nash_par=None):
    """Corre las 6 unidades por separado con paso_m2 y agrega flujos y estados por area a San Gil."""
    cols_agg = ["P", "ETp", "SM_ini", "U_ini", "L_ini", "T_ini", "SM", "U", "L", "T",
                "R", "X", "E", "D", "qr", "qr_t", "qb", "q_total"]
    fechas = pd.to_datetime(forz_u["fecha"].unique())
    acum = pd.DataFrame(0.0, index=fechas, columns=cols_agg)
    partes_u = []

    for _, u in unidades_df.iterrows():
        uid = str(u["unidad_id"])
        peso = float(u["peso"])
        sub = forz_u[forz_u["unidad_id"] == uid].set_index("fecha").loc[fechas]
        df_u, _ = correr_unidad_con_paso_m2(sub["p_mm"], sub["etp_mm"], params_por_unidad[uid], nash_par=nash_par)
        for col in cols_agg:
            acum[col] += peso * df_u[col]
        df_u_save = df_u[["P", "ETp", "SM", "U", "L", "T", "R", "X", "E", "D", "qr_t", "qb", "q_total"]].copy()
        df_u_save["unidad_id"] = uid
        df_u_save = df_u_save.reset_index().rename(columns={"index": "fecha"})
        partes_u.append(df_u_save)

    s_ini = acum["SM_ini"] + acum["U_ini"] + acum["L_ini"] + acum["T_ini"]
    s_fin = acum["SM"] + acum["U"] + acum["L"] + acum["T"]
    res = residuo_diario([acum["P"].values], [acum["E"].values, acum["q_total"].values], s_ini.values, s_fin.values)
    bal = resumen_balance(res)
    assert bal["cierra"], f"Balance agregado semidistribuido no cierra: {bal['max_abs_mm']}"
    return acum, pd.concat(partes_u, ignore_index=True), bal


def evaluar_experimento(nombre, df_agg, bal, q_obs):
    """Evalua metricas en bloques A y B (solo en dias con Q observado)."""
    m_a = metricas_todas(df_agg.loc[BLOQUE_A[0]:BLOQUE_A[1], "q_total"], q_obs.loc[BLOQUE_A[0]:BLOQUE_A[1]])
    m_b = metricas_todas(df_agg.loc[BLOQUE_B[0]:BLOQUE_B[1], "q_total"], q_obs.loc[BLOQUE_B[0]:BLOQUE_B[1]])
    n_anos = len(df_agg) / 365.25
    return {
        "modelo": nombre,
        "A_NSE": round(m_a["NSE"], 4),
        "A_logNSE": round(m_a["logNSE"], 4),
        "A_KGE": round(m_a["KGE"], 4),
        "A_PBIAS_pct": round(m_a["PBIAS_pct"], 2),
        "B_NSE": round(m_b["NSE"], 4),
        "B_logNSE": round(m_b["logNSE"], 4),
        "B_KGE": round(m_b["KGE"], 4),
        "B_PBIAS_pct": round(m_b["PBIAS_pct"], 2),
        "E_mm_ano": round(float(df_agg["E"].sum() / n_anos), 1),
        "qb_sobre_q": round(float(df_agg["qb"].sum() / df_agg["q_total"].sum()), 4),
        "residuo_max_abs_mm": bal["max_abs_mm"],
        "cierra_balance": bal["cierra"],
    }


def graficar(series_por_modelo, df_comp, q_obs):
    """Genera hidrogramas, dispersion y barras de metricas en resultados/m4/."""
    plt.rcParams.update({"font.size": 9.5, "axes.grid": True, "grid.alpha": 0.25})

    # 1. Hidrograma zoom en validacion B (2016-01 a 2018-06: incluye estiaje 2016 y transicion 2017)
    fig, ax = plt.subplots(figsize=(10.0, 4.8), dpi=160)
    ini, fin = "2016-01-01", "2018-06-30"
    q_sub = q_obs.loc[ini:fin]
    ax.plot(q_sub.index, q_sub.values, color="black", linewidth=1.2, alpha=0.8, label="Q observado (San Gil)")
    for nom, col, ls in [("M2_NASH", "#386cb0", "-"), ("M4a_NASH", "#1b9e77", "--"), ("M4b_NASH", "#d95f02", "-.")]:
        s = series_por_modelo[nom].loc[ini:fin, "q_total"]
        ax.plot(s.index, s.values, color=col, linestyle=ls, linewidth=1.3, label=nom)
    ax.set_ylabel("Caudal especifico q (mm/dia)")
    ax.set_title("Hidrogramas en validacion B (2016-2018): M2 vs M4a vs M4b (con Nash)")
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(DIR_OUT / "fig_hidrogramas_m2_m4a_m4b.png")
    plt.close(fig)

    # 2. Dispersion q_sim vs q_obs en Bloque B (variantes Nash)
    fig, axes = plt.subplots(1, 3, figsize=(11.0, 3.8), dpi=160, sharex=True, sharey=True)
    qb_obs = q_obs.loc[BLOQUE_B[0]:BLOQUE_B[1]]
    for ax, nom, col in zip(axes, ["M2_NASH", "M4a_NASH", "M4b_NASH"], ["#386cb0", "#1b9e77", "#d95f02"]):
        q_sim = series_por_modelo[nom].loc[BLOQUE_B[0]:BLOQUE_B[1], "q_total"]
        ok = qb_obs.notna()
        ax.scatter(qb_obs[ok], q_sim[ok], s=6, alpha=0.35, color=col)
        lim = max(float(qb_obs[ok].max()), float(q_sim[ok].max())) * 1.05
        ax.plot([0, lim], [0, lim], "k--", linewidth=1.0)
        nse_b = float(df_comp.loc[df_comp["modelo"] == nom, "B_NSE"].iloc[0])
        ax.set_title(f"{nom} (NSE B = {nse_b:.3f})")
        ax.set_xlabel("q observado (mm/d)")
    axes[0].set_ylabel("q simulado (mm/d)")
    fig.tight_layout()
    fig.savefig(DIR_OUT / "fig_dispersion_m2_m4a_m4b.png")
    plt.close(fig)

    # 3. Barras comparativas de metricas en Bloque B
    fig, ax = plt.subplots(figsize=(8.5, 4.5), dpi=160)
    x = np.arange(len(df_comp))
    w = 0.25
    ax.bar(x - w, df_comp["B_NSE"], width=w, label="NSE (B)", color="#386cb0")
    ax.bar(x, df_comp["B_logNSE"], width=w, label="logNSE (B)", color="#1b9e77")
    ax.bar(x + w, df_comp["B_KGE"], width=w, label="KGE (B)", color="#d95f02")
    ax.set_xticks(x)
    ax.set_xticklabels(df_comp["modelo"], rotation=15)
    ax.set_ylim(0, 0.85)
    ax.set_ylabel("Metrica en validacion B (2011-2022)")
    ax.set_title("Desempeno en validacion B: M2 agregado vs M4a y M4b")
    ax.legend()
    fig.tight_layout()
    fig.savefig(DIR_OUT / "fig_metricas_m2_m4a_m4b.png")
    plt.close(fig)


def main():
    DIR_OUT.mkdir(parents=True, exist_ok=True)
    df_cob = extraer_mapbiomas_y_parametros_m4b()

    forz_u = pd.read_csv(CSV_FORZ_U, parse_dates=["fecha"])
    forz_c = pd.read_csv(CSV_FORZ_C, parse_dates=["fecha"]).set_index("fecha")
    q_obs = q_obs_mm().reindex(forz_c.index)

    par_v1, _ = leer_parametros_m2(CSV_CAL_V1)
    par_nash, nash_par = leer_parametros_m2(CSV_CAL_NASH)

    resultados_tabla = []
    series_agg = {}
    series_unidades_lista = []

    # 1. M2 agregado (V1 y NASH)
    for nombre, par, np_opt in [("M2_V1", par_v1, None), ("M2_NASH", par_nash, nash_par)]:
        df_m2, bal = correr_unidad_con_paso_m2(forz_c["p_mm"], forz_c["etp_mm"], par, nash_par=np_opt)
        series_agg[nombre] = df_m2
        resultados_tabla.append(evaluar_experimento(nombre, df_m2, bal, q_obs))

    # 2. M4a (forzantes espaciales, parametros homogeneos de M2)
    for nombre, par, np_opt in [("M4a_V1", par_v1, None), ("M4a_NASH", par_nash, nash_par)]:
        p_u = {str(uid): par for uid in df_cob["unidad_id"]}
        df_agg, df_u, bal = correr_semidistribuido(forz_u, df_cob, p_u, nash_par=np_opt)
        series_agg[nombre] = df_agg
        df_u["modelo"] = nombre
        series_unidades_lista.append(df_u)
        resultados_tabla.append(evaluar_experimento(nombre, df_agg, bal, q_obs))

    # 3. M4b (parametrizacion fisica a priori: FC_i = AWC_200cm_i, LP_i = MapBiomas, sin re-calibrar)
    for nombre, par_base, np_opt in [("M4b_V1", par_v1, None), ("M4b_NASH", par_nash, nash_par)]:
        p_u = {}
        for _, r in df_cob.iterrows():
            par_i = par_base.copy()
            par_i["FC"] = float(r["FC_awc200cm_mm"])
            par_i["LP"] = float(r["LP_m4b"])
            p_u[str(r["unidad_id"])] = par_i
        df_agg, df_u, bal = correr_semidistribuido(forz_u, df_cob, p_u, nash_par=np_opt)
        series_agg[nombre] = df_agg
        df_u["modelo"] = nombre
        series_unidades_lista.append(df_u)
        resultados_tabla.append(evaluar_experimento(nombre, df_agg, bal, q_obs))

    df_comp = pd.DataFrame(resultados_tabla)
    df_comp.to_csv(DIR_OUT / "comparacion_m2_m4a_m4b.csv", index=False)

    # Guardar series diarias agregadas (en formato ancho limpio) y por unidad
    df_agg_save = pd.DataFrame({"fecha": forz_c.index.strftime("%Y-%m-%d")})
    for nom, df_s in series_agg.items():
        for col in ["q_total", "qr_t", "qb", "E", "SM", "U", "L", "T"]:
            df_agg_save[f"{nom}_{col}"] = np.round(df_s[col].values, 5)
    df_agg_save.to_csv(DIR_OUT / "series_agregadas_m2_m4a_m4b.csv", index=False)

    df_u_all = pd.concat(series_unidades_lista, ignore_index=True)
    df_u_all["fecha"] = pd.to_datetime(df_u_all["fecha"]).dt.strftime("%Y-%m-%d")
    df_u_all.to_csv(DIR_OUT / "series_unidades_m4a_m4b.csv", index=False)

    graficar(series_agg, df_comp, q_obs)

    print("=== COBERTURAS MAPBIOMAS 2022 Y PARAMETROS A PRIORI M4b ===")
    print(df_cob[["unidad_id", "area_km2", "bosque_pct", "paramo_arbustal_pct",
                  "mosaico_agro_pasto_pct", "urbano_sinveg_agua_pct", "LP_m4b", "FC_awc200cm_mm"]].to_string(index=False))
    print("\n=== COMPARACION M2 AGREGADO VS M4a VS M4b ===")
    print(df_comp.to_string(index=False))


if __name__ == "__main__":
    main()

"""Modulo B (F7): curvas theta(psi) y K(theta) con Rosetta H3, contraste SoilGrids, flujo de Darcy y escorrentia.

Entradas (100 % reales de F0 y F3; no usa caudales observados)
  resultados/suelos/suelos_capas_unidades_fonce.csv   propiedades por unidad y horizonte (SoilGrids v2.0)
  resultados/suelos/suelos_unidades_fonce.csv         pesos de area de las 6 unidades disjuntas
  resultados/imerg/imerg_diaria_cuencas.csv           lluvia diaria IMERG V07 por cuenca (1998-2022)
  resultados/pluviometros/pl_diaria_depurada.csv      lluvia diaria depurada de 7 pluviometros (1998-2022)

Salidas (resultados/modulo_b/)
  rosetta_parametros_capas.csv          parametros Mualem-van Genuchten (Rosetta H3) y puntos CC/PMP
  contraste_rosetta_vs_soilgrids.csv    metricas de sesgo y RMSE entre Rosetta H3 y SoilGrids
  curvas_retencion_k_unidades.csv       curvas theta(psi) y K(theta) en malla logaritmica de succion
  mecanismos_escorrentia_lluvia.csv     contraste Ks superficial/subsuperficial vs percentiles de lluvia
  darcy_paso_a_paso_24027040.md         calculo a mano de Darcy vertical y lateral para Mogoticos
  fig_curvas_retencion_theta_psi.png    curvas theta(psi) + puntos observados SoilGrids (330 y 15 000 cm)
  fig_conductividad_k_theta.png         curvas K(theta) por horizonte mostrando impedancia subsuperficial
  fig_contraste_rosetta_soilgrids.png   dispersion y sesgo Rosetta H3 vs SoilGrids segun SOC y profundidad
  fig_mecanismos_ks_vs_lluvia.png       perfil vertical de Ks frente a lluvia diaria maxima y P99

Uso, desde la carpeta de la entrega:
  python codigo/33_modulo_b_rosetta_darcy.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from rosetta import rosetta

RAIZ = Path(__file__).resolve().parent.parent
CSV_CAPAS = RAIZ / "resultados/suelos/suelos_capas_unidades_fonce.csv"
CSV_UNIDADES = RAIZ / "resultados/suelos/suelos_unidades_fonce.csv"
CSV_IMERG = RAIZ / "resultados/imerg/imerg_diaria_cuencas.csv"
CSV_PL = RAIZ / "resultados/pluviometros/pl_diaria_depurada.csv"
DIR_OUT = RAIZ / "resultados/modulo_b"

PSI_CC_CM = 330.0
PSI_PMP_CM = 15000.0
L_MUALEM = 0.5  # exponente clasico de conectividad de poros de Mualem (1976)


def theta_van_genuchten(psi_abs_cm, theta_r, theta_s, alpha_1_cm, n_vg):
    """Curva de retencion de van Genuchten (1980) para succion positiva |psi| en cm."""
    m_vg = 1.0 - 1.0 / n_vg                                          # ec. van Genuchten, m = 1 - 1/n
    termino = 1.0 + (alpha_1_cm * psi_abs_cm) ** n_vg                # termino de saturacion
    se = termino ** (-m_vg)                                          # saturacion efectiva Se(psi)
    theta = theta_r + (theta_s - theta_r) * se                       # contenido volumetrico cm3/cm3
    return theta, se


def k_mualem_van_genuchten(se, ks_cm_dia, n_vg, l_mualem=L_MUALEM):
    """Conductividad hidraulica no saturada K(Se) de Mualem-van Genuchten (1976/1980) en cm/dia."""
    m_vg = 1.0 - 1.0 / n_vg
    se_segura = np.clip(se, 1e-12, 1.0)
    corchete = 1.0 - (1.0 - se_segura ** (1.0 / m_vg)) ** m_vg       # integral de Mualem
    k_cm_dia = ks_cm_dia * (se_segura ** l_mualem) * (corchete ** 2)
    return k_cm_dia


def agregar_capas_cuenca(df_capas, df_unidades):
    """Calcula el promedio ponderado por area de la cuenca completa (24027010_total) para cada horizonte."""
    pesos = df_unidades.loc[df_unidades["unidad_id"] != "24027010_total", ["unidad_id", "peso"]]
    m = df_capas.merge(pesos, on="unidad_id", how="inner")
    cols = ["espesor_mm", "sand_pct", "silt_pct", "clay_pct", "bdod_g_cm3", "soc_g_kg",
            "theta_fc_cm3_cm3", "theta_pmp_cm3_cm3", "awc_vol_cm3_cm3"]
    filas = []
    for prof, grp in m.groupby("profundidad_cm", sort=False):
        fila = {"unidad_id": "24027010_total", "nombre": "Cuenca Fonce (ponderada)", "profundidad_cm": prof}
        for col in cols:
            if col == "espesor_mm":
                fila[col] = float(grp[col].iloc[0])
            else:
                fila[col] = float((grp[col] * grp["peso"]).sum())
        filas.append(fila)
    return pd.concat([df_capas, pd.DataFrame(filas)], ignore_index=True)


def ejecutar_rosetta_h3(df):
    """Aplica Rosetta v3 modelo H3 (sand, silt, clay, bdod) con media geometrica para alpha, n y Ks."""
    entradas = df[["sand_pct", "silt_pct", "clay_pct", "bdod_g_cm3"]].values.tolist()
    medias, desviaciones, codigos = rosetta(3, entradas, estimate_type="geo")
    assert (codigos == 3).all(), f"Se esperaba modelo H3 (codigo 3), se obtuvo {codigos}"

    res = df.copy()
    res["rosetta_codigo"] = codigos
    res["theta_r"] = np.round(medias[:, 0], 5)
    res["theta_s"] = np.round(medias[:, 1], 5)
    res["alpha_1_cm"] = np.round(medias[:, 2], 6)
    res["n_vg"] = np.round(medias[:, 3], 4)
    res["m_vg"] = np.round(1.0 - 1.0 / medias[:, 3], 4)
    res["Ks_cm_dia"] = np.round(medias[:, 4], 3)
    res["Ks_mm_dia"] = np.round(medias[:, 4] * 10.0, 2)
    res["K0_cm_dia"] = np.round(medias[:, 5], 3)
    res["L_par"] = np.round(medias[:, 6], 4)
    res["sd_theta_s"] = np.round(desviaciones[:, 1], 5)
    res["sd_Ks_cm_dia"] = np.round(desviaciones[:, 4], 3)

    theta_cc_ros, se_cc = theta_van_genuchten(PSI_CC_CM, medias[:, 0], medias[:, 1], medias[:, 2], medias[:, 3])
    theta_pmp_ros, _ = theta_van_genuchten(PSI_PMP_CM, medias[:, 0], medias[:, 1], medias[:, 2], medias[:, 3])
    k_cc_ros = k_mualem_van_genuchten(se_cc, medias[:, 4], medias[:, 3])

    res["theta_cc_rosetta"] = np.round(theta_cc_ros, 5)
    res["theta_pmp_rosetta"] = np.round(theta_pmp_ros, 5)
    res["awc_vol_rosetta"] = np.round(theta_cc_ros - theta_pmp_ros, 5)
    res["K_cc_cm_dia"] = np.round(k_cc_ros, 5)
    res["sesgo_theta_cc"] = np.round(theta_cc_ros - res["theta_fc_cm3_cm3"], 5)
    res["sesgo_theta_pmp"] = np.round(theta_pmp_ros - res["theta_pmp_cm3_cm3"], 5)
    res["sesgo_awc_vol"] = np.round(res["awc_vol_rosetta"] - res["awc_vol_cm3_cm3"], 5)
    return res


def resumir_contraste(df_ros):
    """Calcula ME y RMSE entre Rosetta H3 y SoilGrids por grupo (unidades y horizontes)."""
    sub = df_ros[df_ros["unidad_id"] != "24027010_total"].copy()
    filas = []

    def metricas(grupo, tipo_grupo, nombre_grupo):
        return {
            "agrupacion": tipo_grupo,
            "grupo": nombre_grupo,
            "n_capas": len(grupo),
            "soc_medio_g_kg": round(float(grupo["soc_g_kg"].mean()), 2),
            "me_theta_cc": round(float(grupo["sesgo_theta_cc"].mean()), 5),
            "rmse_theta_cc": round(float(np.sqrt((grupo["sesgo_theta_cc"] ** 2).mean())), 5),
            "me_theta_pmp": round(float(grupo["sesgo_theta_pmp"].mean()), 5),
            "rmse_theta_pmp": round(float(np.sqrt((grupo["sesgo_theta_pmp"] ** 2).mean())), 5),
            "me_awc_vol": round(float(grupo["sesgo_awc_vol"].mean()), 5),
            "rmse_awc_vol": round(float(np.sqrt((grupo["sesgo_awc_vol"] ** 2).mean())), 5),
        }

    filas.append(metricas(sub, "global", "36_capas_6_unidades"))
    for uid, grp in sub.groupby("unidad_id", sort=False):
        filas.append(metricas(grp, "unidad", uid))
    for prof, grp in sub.groupby("profundidad_cm", sort=False):
        filas.append(metricas(grp, "horizonte", prof))
    return pd.DataFrame(filas)


def generar_curvas_malla(df_ros):
    """Evalua theta(psi) y K(theta) sobre una malla logaritmica de succion para horizontes clave."""
    succiones = np.unique(np.sort(np.concatenate([np.logspace(0, 6, 121), [PSI_CC_CM, PSI_PMP_CM]])))
    horizontes_clave = ["0-5cm", "30-60cm", "100-200cm"]
    sub = df_ros[df_ros["profundidad_cm"].isin(horizontes_clave)]

    filas = []
    for _, r in sub.iterrows():
        theta, se = theta_van_genuchten(succiones, r["theta_r"], r["theta_s"], r["alpha_1_cm"], r["n_vg"])
        k_cm_d = k_mualem_van_genuchten(se, r["Ks_cm_dia"], r["n_vg"])
        for psi, th, s_ef, k_val in zip(succiones, theta, se, k_cm_d):
            filas.append({
                "unidad_id": r["unidad_id"],
                "profundidad_cm": r["profundidad_cm"],
                "psi_abs_cm": round(float(psi), 3),
                "theta_cm3_cm3": round(float(th), 5),
                "Se": round(float(s_ef), 5),
                "K_cm_dia": float(f"{k_val:.6e}"),
            })
    return pd.DataFrame(filas)


def analizar_mecanismos_lluvia(df_ros):
    """Compara Ks superficial y subsuperficial frente a cuantiles reales de lluvia diaria (1998-2022)."""
    imerg = pd.read_csv(CSV_IMERG)
    pl = pd.read_csv(CSV_PL)
    pl_valid = pl["p_mm"].dropna()

    # Mapeo de cada unidad a su serie IMERG mas representativa (para las intercuencas se usa 24027010/24027070).
    mapa_imerg = {
        "24027030": 24027030,
        "24027050": 24027050,
        "24027070_int": 24027070,
        "24027040": 24027040,
        "24027060": 24027060,
        "24027010_int": 24027010,
        "24027010_total": 24027010,
    }

    filas = []
    for uid, grp in df_ros.groupby("unidad_id", sort=False):
        ks_sup = float(grp.loc[grp["profundidad_cm"] == "0-5cm", "Ks_mm_dia"].iloc[0])
        ks_sub = float(grp.loc[grp["profundidad_cm"] == "30-60cm", "Ks_mm_dia"].iloc[0])
        ks_prof = float(grp.loc[grp["profundidad_cm"] == "100-200cm", "Ks_mm_dia"].iloc[0])

        gid_imerg = mapa_imerg[uid]
        p_im = imerg.loc[imerg["gauge_id"] == gid_imerg, "p_imerg_mm"]
        dias_supera_sup = int((p_im > ks_sup).sum())
        dias_supera_sub = int((p_im > ks_sub).sum())

        filas.append({
            "unidad_id": uid,
            "Ks_0_5cm_mm_dia": round(ks_sup, 1),
            "Ks_30_60cm_mm_dia": round(ks_sub, 1),
            "Ks_100_200cm_mm_dia": round(ks_prof, 1),
            "razon_Ks_sup_sub": round(ks_sup / ks_sub, 2),
            "imerg_p95_mm_dia": round(float(p_im.quantile(0.95)), 2),
            "imerg_p99_mm_dia": round(float(p_im.quantile(0.99)), 2),
            "imerg_max_mm_dia": round(float(p_im.max()), 2),
            "pl_estaciones_p99_mm_dia": round(float(pl_valid.quantile(0.99)), 2),
            "pl_estaciones_max_mm_dia": round(float(pl_valid.max()), 2),
            "dias_imerg_gt_Ks_sup": dias_supera_sup,
            "dias_imerg_gt_Ks_sub": dias_supera_sub,
        })
    return pd.DataFrame(filas)


def escribir_darcy_paso_a_paso(df_ros, unidad_id="24027040"):
    """Calcula y documenta paso a paso el flujo de Darcy vertical (no saturado) y lateral (saturado)."""
    sub = df_ros[df_ros["unidad_id"] == unidad_id].set_index("profundidad_cm")
    c1 = sub.loc["5-15cm"]   # centro z1 = 10 cm
    c2 = sub.loc["30-60cm"]  # centro z2 = 45 cm
    z1_cm, z2_cm = 10.0, 45.0
    dz_cm = z2_cm - z1_cm    # 35.0 cm

    escenarios = [
        ("Seco (cercano a PMP)", -10000.0, -15000.0),
        ("Capacidad de campo (drenaje gravitacional)", -330.0, -330.0),
        ("Frente de infiltracion humedo", -30.0, -330.0),
    ]

    lineas = [
        f"# Flujo de Darcy paso a paso: Puente Cabra (Mogoticos) ({unidad_id})",
        "",
        "## 1. Flujo vertical no saturado entre 5-15 cm ($z_1 = 10$ cm) y 30-60 cm ($z_2 = 45$ cm)",
        f"- Separacion vertical: $\\Delta z = z_2 - z_1 = {dz_cm:.1f}$ cm.",
        f"- Capa 1 (`5-15cm`): $\\theta_r={c1['theta_r']:.4f}$, $\\theta_s={c1['theta_s']:.4f}$, $\\alpha={c1['alpha_1_cm']:.5f}\\text{{ cm}}^{{-1}}$, $n={c1['n_vg']:.4f}$, $K_s={c1['Ks_cm_dia']:.2f}$ cm/dia.",
        f"- Capa 2 (`30-60cm`): $\\theta_r={c2['theta_r']:.4f}$, $\\theta_s={c2['theta_s']:.4f}$, $\\alpha={c2['alpha_1_cm']:.5f}\\text{{ cm}}^{{-1}}$, $n={c2['n_vg']:.4f}$, $K_s={c2['Ks_cm_dia']:.2f}$ cm/dia.",
        "- Carga hidraulica total (eje $z$ positivo hacia abajo): $H_k = \\psi_k - z_k$.",
        "- Conductividad efectiva de interfaz (media geometrica): $K_{\\text{eff}} = \\sqrt{K_1(\\theta_1) \\cdot K_2(\\theta_2)}$.",
        "- Ecuacion de Darcy-Buckingham: $q_z = -K_{\\text{eff}} \\frac{H_2 - H_1}{z_2 - z_1}$ (positivo = flujo descendente).",
        "",
        "| Escenario | $\\psi_1$ (cm) | $\\psi_2$ (cm) | $\\theta_1$ | $\\theta_2$ | $K_1$ (cm/d) | $K_2$ (cm/d) | $K_{\\text{eff}}$ (cm/d) | $-\\Delta H/\\Delta z$ | $q_z$ (cm/d) | $q_z$ (mm/d) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for nombre_esc, psi1, psi2 in escenarios:
        th1, se1 = theta_van_genuchten(abs(psi1), c1["theta_r"], c1["theta_s"], c1["alpha_1_cm"], c1["n_vg"])
        th2, se2 = theta_van_genuchten(abs(psi2), c2["theta_r"], c2["theta_s"], c2["alpha_1_cm"], c2["n_vg"])
        k1 = float(k_mualem_van_genuchten(se1, c1["Ks_cm_dia"], c1["n_vg"]))
        k2 = float(k_mualem_van_genuchten(se2, c2["Ks_cm_dia"], c2["n_vg"]))
        keff = float(np.sqrt(k1 * k2))
        h1 = psi1 - z1_cm
        h2 = psi2 - z2_cm
        grad = -(h2 - h1) / dz_cm
        qz_cm_d = keff * grad
        lineas.append(
            f"| {nombre_esc} | {psi1:.0f} | {psi2:.0f} | {th1:.4f} | {th2:.4f} | "
            f"{k1:.3e} | {k2:.3e} | {keff:.3e} | {grad:.3f} | {qz_cm_d:.4f} | {qz_cm_d * 10.0:.3f} |"
        )

    lineas.extend([
        "",
        "## 2. Flujo subsuperficial lateral saturado en ladera ($q_{\\text{lat}} = K_s \\sin\\beta$)",
        "Pendientes parametricas representativas de laderas andinas (5, 15 y 25 grados):",
        "",
        "| Capa (cm) | Espesor (mm) | $K_s$ (cm/d) | $q_{\\text{lat}}$ ($5^\\circ$, mm/d) | $q_{\\text{lat}}$ ($15^\\circ$, mm/d) | $q_{\\text{lat}}$ ($25^\\circ$, mm/d) |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for prof, r in sub.iterrows():
        ks_mm = r["Ks_mm_dia"]
        ql5 = ks_mm * np.sin(np.deg2rad(5.0))
        ql15 = ks_mm * np.sin(np.deg2rad(15.0))
        ql25 = ks_mm * np.sin(np.deg2rad(25.0))
        lineas.append(
            f"| {prof} | {int(r['espesor_mm'])} | {r['Ks_cm_dia']:.2f} | {ql5:.1f} | {ql15:.1f} | {ql25:.1f} |"
        )

    # 3. Actividad 3 (Modulo B): flujo saturado entre dos cargas, almacenamiento libre Sy y j vs j/n_e
    c_prof = sub.loc["100-200cm"]
    ks_m_dia = float(c_prof["Ks_cm_dia"]) / 100.0
    theta_s_prof = float(c_prof["theta_s"])
    theta_cc_sg = float(c_prof["theta_fc_cm3_cm3"])
    sy_estimado = theta_s_prof - theta_cc_sg  # drenaje gravitacional efectivo ~ n_e
    n_e = sy_estimado

    ancho_m, espesor_m = 100.0, 5.0
    area_trans_m2 = ancho_m * espesor_m
    longitud_m, dh_m = 200.0, 10.0
    grad_sat = dh_m / longitud_m
    j_darcy_m_dia = ks_m_dia * grad_sat
    q_sat_m3_dia = j_darcy_m_dia * area_trans_m2
    v_poro_m_dia = j_darcy_m_dia / n_e

    area_parcela_m2 = 1.0e6  # 1 km2 de referencia
    dh_freatico_m = -0.50
    dv_m3 = sy_estimado * area_parcela_m2 * dh_freatico_m
    dl_mm = sy_estimado * dh_freatico_m * 1000.0

    lineas.extend([
        "",
        "## 3. Actividad 3 (Modulo B): flujo saturado, almacenamiento libre ($S_y$) y velocidad en poros ($j/n_e$)",
        f"Tomando la capa profunda `100-200cm` de {unidad_id}: "
        f"$K_s = {c_prof['Ks_cm_dia']:.2f}$ cm/dia $= {ks_m_dia:.4f}$ m/dia; "
        f"$\\theta_s = {theta_s_prof:.4f}$ y $\\theta_{{CC,\\text{{SG}}}} = {theta_cc_sg:.4f}$ "
        f"$\\Rightarrow S_y \\approx n_e = \\theta_s - \\theta_{{CC}} = {sy_estimado:.4f}$.",
        "",
        f"1. **Flujo saturado entre dos cargas hidraulicas ($Q = K_s A_{{\\text{{trans}}}} \\Delta H / L$):**",
        f"   - Seccion transversal $A_{{\\text{{trans}}}} = {ancho_m:.0f}\\text{{ m}} \\times {espesor_m:.0f}\\text{{ m}} = {area_trans_m2:.0f}\\text{{ m}}^2$, "
        f"distancia $L = {longitud_m:.0f}$ m, diferencia de carga $\\Delta H = {dh_m:.1f}$ m ($i = \\Delta H/L = {grad_sat:.3f}$).",
        f"   - $Q = {ks_m_dia:.4f} \\times {area_trans_m2:.0f} \\times {grad_sat:.3f} = \\mathbf{{{q_sat_m3_dia:.2f}\\text{{ m}}^3/\\text{{dia}}}}$ "
        f"(${q_sat_m3_dia * 1000.0 / 86400.0:.3f}$ L/s).",
        f"2. **Cambio de almacenamiento en acuifero libre ($\\Delta V \\approx S_y A \\Delta h$):**",
        f"   - Para $1\\text{{ km}}^2$ ($A = 10^6\\text{{ m}}^2$) y un descenso freatico $\\Delta h = {dh_freatico_m:.2f}$ m:",
        f"   - $\\Delta V = {sy_estimado:.4f} \\times 10^6 \\times ({dh_freatico_m:.2f}) = \\mathbf{{{dv_m3:,.0f}\\text{{ m}}^3}}$ "
        f"(lamina equivalente drenada $= {abs(dl_mm):.1f}$ mm).",
        f"3. **Velocidad de Darcy ($j$) vs velocidad media real en los poros ($v = j/n_e$):**",
        f"   - Flujo especifico (Darcy): $j = K_s (\\Delta H / L) = {ks_m_dia:.4f} \\times {grad_sat:.3f} = \\mathbf{{{j_darcy_m_dia:.5f}\\text{{ m/dia}}}}$ "
        f"(trata toda la seccion como si fuera agua).",
        f"   - Velocidad media en los poros: $v = j / n_e = {j_darcy_m_dia:.5f} / {n_e:.4f} = \\mathbf{{{v_poro_m_dia:.5f}\\text{{ m/dia}}}}$ "
        f"(${v_poro_m_dia / j_darcy_m_dia:.2f}\\times$ mayor que $j$; tiempo de transito real en $L={longitud_m:.0f}$ m: "
        f"${longitud_m / v_poro_m_dia / 365.25:.1f}$ anos vs ${longitud_m / j_darcy_m_dia / 365.25:.1f}$ anos aparente con $j$).",
    ])

    ruta = DIR_OUT / f"darcy_paso_a_paso_{unidad_id}.md"
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return ruta


def graficar_resultados(df_ros, df_curvas, df_mec):
    """Genera las 4 figuras diagnosticas del Modulo B en resultados/modulo_b/."""
    plt.rcParams.update({"font.size": 9.5, "axes.grid": True, "grid.alpha": 0.25})

    # 1. Curvas theta(psi) + puntos observados de SoilGrids
    fig, ax = plt.subplots(figsize=(7.5, 5.0), dpi=160)
    colores = {"24027030": "#1b9e77", "24027040": "#d95f02", "24027010_total": "#386cb0"}
    nombres = {"24027030": "Pienta (44.8% Andisoles)", "24027040": "Mogoticos (6.2% Andisoles)", "24027010_total": "Cuenca Fonce (media)"}
    estilos = {"0-5cm": "-", "30-60cm": "--"}

    for uid in ["24027030", "24027040", "24027010_total"]:
        for prof in ["0-5cm", "30-60cm"]:
            c = df_curvas[(df_curvas["unidad_id"] == uid) & (df_curvas["profundidad_cm"] == prof)]
            ax.plot(c["psi_abs_cm"], c["theta_cm3_cm3"], linestyle=estilos[prof], color=colores[uid],
                    linewidth=1.8, label=f"{nombres[uid]} ({prof})")
            r = df_ros[(df_ros["unidad_id"] == uid) & (df_ros["profundidad_cm"] == prof)].iloc[0]
            if prof == "0-5cm":
                ax.scatter([PSI_CC_CM, PSI_PMP_CM], [r["theta_fc_cm3_cm3"], r["theta_pmp_cm3_cm3"]],
                           color=colores[uid], edgecolor="black", zorder=5, s=45)

    ax.axvline(PSI_CC_CM, color="gray", linestyle=":", linewidth=1.0)
    ax.axvline(PSI_PMP_CM, color="gray", linestyle=":", linewidth=1.0)
    ax.text(PSI_CC_CM * 1.15, 0.56, "CC (330 cm)", fontsize=8.5, color="dimgray")
    ax.text(PSI_PMP_CM * 1.15, 0.56, "PMP (15 000 cm)", fontsize=8.5, color="dimgray")
    ax.set_xscale("log")
    ax.set_xlabel("Succion matricial |psi| (cm)")
    ax.set_ylabel("Contenido volumetrico de agua theta (cm3/cm3)")
    ax.set_title("Curvas de retencion Rosetta H3 vs puntos SoilGrids (marcadores en 0-5 cm)")
    ax.legend(fontsize=7.8, loc="lower left")
    fig.tight_layout()
    fig.savefig(DIR_OUT / "fig_curvas_retencion_theta_psi.png")
    plt.close(fig)

    # 2. Curvas K(theta) por horizonte (Cuenca Fonce media)
    fig, ax = plt.subplots(figsize=(7.2, 4.8), dpi=160)
    estilos_h = {"0-5cm": ("#1b9e77", "-"), "30-60cm": ("#d95f02", "--"), "100-200cm": ("#7570b3", "-.")}
    for prof, (col, ls) in estilos_h.items():
        c = df_curvas[(df_curvas["unidad_id"] == "24027010_total") & (df_curvas["profundidad_cm"] == prof)]
        ax.plot(c["theta_cm3_cm3"], c["K_cm_dia"], color=col, linestyle=ls, linewidth=2.0, label=f"Cuenca Fonce ({prof})")
    ax.set_yscale("log")
    ax.set_ylim(1e-8, 2e2)
    ax.set_xlabel("Contenido volumetrico de agua theta (cm3/cm3)")
    ax.set_ylabel("Conductividad hidraulica K(theta) (cm/dia)")
    ax.set_title("Conductividad hidraulica no saturada Mualem-van Genuchten (Rosetta H3)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(DIR_OUT / "fig_conductividad_k_theta.png")
    plt.close(fig)

    # 3. Contraste Rosetta H3 vs SoilGrids coloreado por SOC
    sub = df_ros[df_ros["unidad_id"] != "24027010_total"]
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.3), dpi=160)
    for ax, col_sg, col_ros, titulo in [
        (axes[0], "theta_fc_cm3_cm3", "theta_cc_rosetta", "Capacidad de campo (330 cm)"),
        (axes[1], "theta_pmp_cm3_cm3", "theta_pmp_rosetta", "Punto de marchitez (15 000 cm)"),
    ]:
        sc = ax.scatter(sub[col_sg], sub[col_ros], c=sub["soc_g_kg"], cmap="viridis", edgecolor="k", s=45)
        lims = [min(sub[col_sg].min(), sub[col_ros].min()) - 0.02, max(sub[col_sg].max(), sub[col_ros].max()) + 0.02]
        ax.plot(lims, lims, "r--", linewidth=1.2, label="1:1")
        ax.set_xlim(lims)
        ax.set_ylim(lims)
        ax.set_xlabel("SoilGrids v2.0 (cm3/cm3)")
        ax.set_ylabel("Rosetta H3 (cm3/cm3)")
        ax.set_title(titulo)
        ax.legend(loc="upper left")
    fig.colorbar(sc, ax=axes.ravel().tolist(), label="SOC (g/kg)", shrink=0.9)
    fig.suptitle("Contraste Rosetta H3 vs SoilGrids v2.0 en las 36 capas del Fonce", y=1.02)
    fig.savefig(DIR_OUT / "fig_contraste_rosetta_soilgrids.png", bbox_inches="tight")
    plt.close(fig)

    # 4. Ks por profundidad vs lluvia diaria
    fig, ax = plt.subplots(figsize=(7.5, 4.8), dpi=160)
    mec_u = df_mec[df_mec["unidad_id"] != "24027010_total"]
    x = np.arange(len(mec_u))
    w = 0.25
    ax.bar(x - w, mec_u["Ks_0_5cm_mm_dia"], width=w, label="Ks 0-5 cm (mm/dia)", color="#1b9e77")
    ax.bar(x, mec_u["Ks_30_60cm_mm_dia"], width=w, label="Ks 30-60 cm (mm/dia)", color="#d95f02")
    ax.bar(x + w, mec_u["Ks_100_200cm_mm_dia"], width=w, label="Ks 100-200 cm (mm/dia)", color="#7570b3")
    ax.axhline(mec_u["imerg_max_mm_dia"].max(), color="crimson", linestyle="--", linewidth=1.4,
               label=f"Max IMERG diario ({mec_u['imerg_max_mm_dia'].max():.1f} mm/d)")
    ax.axhline(mec_u["pl_estaciones_max_mm_dia"].iloc[0], color="black", linestyle=":", linewidth=1.4,
               label=f"Max pluviometro depurado ({mec_u['pl_estaciones_max_mm_dia'].iloc[0]:.1f} mm/d)")
    ax.set_xticks(x)
    ax.set_xticklabels(mec_u["unidad_id"], rotation=15)
    ax.set_ylabel("Tasa (mm/dia)")
    ax.set_title("Conductividad saturada Ks (Rosetta H3) vs maximos diarios de lluvia (1998-2022)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(DIR_OUT / "fig_mecanismos_ks_vs_lluvia.png")
    plt.close(fig)


def main():
    DIR_OUT.mkdir(parents=True, exist_ok=True)
    df_capas = pd.read_csv(CSV_CAPAS)
    df_unidades = pd.read_csv(CSV_UNIDADES)

    df_completo = agregar_capas_cuenca(df_capas, df_unidades)
    df_ros = ejecutar_rosetta_h3(df_completo)
    df_ros.to_csv(DIR_OUT / "rosetta_parametros_capas.csv", index=False)

    df_contraste = resumir_contraste(df_ros)
    df_contraste.to_csv(DIR_OUT / "contraste_rosetta_vs_soilgrids.csv", index=False)

    df_curvas = generar_curvas_malla(df_ros)
    df_curvas.to_csv(DIR_OUT / "curvas_retencion_k_unidades.csv", index=False)

    df_mec = analizar_mecanismos_lluvia(df_ros)
    df_mec.to_csv(DIR_OUT / "mecanismos_escorrentia_lluvia.csv", index=False)

    ruta_darcy = escribir_darcy_paso_a_paso(df_ros, unidad_id="24027040")
    graficar_resultados(df_ros, df_curvas, df_mec)

    print("=== PARAMETROS ROSETTA H3 (CUENCA PONDERADA 24027010_total) ===")
    cols_p = ["profundidad_cm", "theta_r", "theta_s", "alpha_1_cm", "n_vg", "Ks_cm_dia",
              "theta_cc_rosetta", "theta_fc_cm3_cm3", "theta_pmp_rosetta", "theta_pmp_cm3_cm3"]
    print(df_ros.loc[df_ros["unidad_id"] == "24027010_total", cols_p].to_string(index=False))
    print("\n=== CONTRASTE ROSETTA H3 VS SOILGRIDS (ME Y RMSE) ===")
    print(df_contraste.to_string(index=False))
    print("\n=== MECANISMOS DE ESCORRENTIA: Ks VS LLUVIA DIARIA ===")
    print(df_mec.to_string(index=False))
    print(f"\nDarcy paso a paso guardado en: {ruta_darcy.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()

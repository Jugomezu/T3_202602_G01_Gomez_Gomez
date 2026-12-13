"""Tablas LaTeX del informe escritas directo desde los CSV de `resultados/` (no corre ni calibra ningun modelo).

Asi ninguna cifra de las tablas se copia a mano: si un resultado cambia, se vuelve a correr este script y el informe
toma la cifra nueva. Cada tabla queda en informe/tablas/<nombre>.tex y el informe la incluye con \\input.

Uso: python codigo/29_tablas_informe.py
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
RES = RAIZ / "resultados"
SALIDA = RAIZ / "informe" / "tablas"

# Configuraciones calibradas: nombre en el informe, archivo, prefijo de cal/val y que significa cada bloque
CONFIGS_M2 = [
    ("M2 V1", "V1", "A 1999--2010", "B 2011--2022"),
    ("M2 V2", "V2", "B 2011--2022", "A 1999--2010"),
    ("M2 V3", "V3", "h\\'umedos", "secos"),
    ("M2 V4", "V4", "secos", "h\\'umedos"),
    ("M2 KGE", "KGE", "A 1999--2010", "B 2011--2022"),
    ("M2 Nash", "NASH", "A 1999--2010", "B 2011--2022"),
]


def leer_valores(ruta):
    """Los CSV de calibracion son de dos columnas (nombre, valor); se leen como un diccionario."""
    tabla = pd.read_csv(ruta, index_col=0)
    return tabla["valor"].to_dict()


def numero(valor, decimales):
    return f"{float(valor):.{decimales}f}"


def escribir(nombre, lineas):
    (SALIDA / f"{nombre}.tex").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print("tabla:", nombre)


def tabla_balance():
    medio = pd.read_csv(RES / "balance" / "balance_anual_medio.csv")
    rotulos = {"P media (IMERG+PL)/2": "P media (D3)", "solo IMERG": "Solo IMERG", "solo pluviometros": "Solo pluvi\\'ometros"}
    lineas = [r"\begin{tabular}{lrrrrrrr}", r"\toprule",
              r"Escenario de lluvia & $P$ & $q$ & $C=q/P$ & $P-q$ & $ET_p$ & $ET_p/P$ & ET Budyko--Fu \\",
              r"\midrule"]
    for _, fila in medio.iterrows():
        lineas.append(f"{rotulos[fila.escenario_lluvia]} & {fila.P_mm_ano:.0f} & {fila.q_mm_ano:.0f} & {fila.C:.2f} & "
                      f"{fila.P_menos_q_mm_ano:.0f} & {fila.ETp_mm_ano:.0f} & {fila.phi_ETp_sobre_P:.2f} & "
                      f"{fila.ET_budyko_fu_mm_ano:.0f} \\\\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_balance", lineas)


def tabla_et_modelos():
    et = pd.read_csv(RES / "balance" / "et_modelos_vs_balance.csv")
    et = et[~et.modelo.str.startswith("referencias")]
    lineas = [r"\begin{tabular}{lrrrrrr}", r"\toprule",
              r"Modelo & ET real & $q$ sim. & ET/$ET_p$ & $-\,(P-q)$ & $-$\,Budyko--Fu & $-$\,productos T2 \\",
              r"\midrule"]
    for _, fila in et.iterrows():
        lineas.append(f"{fila.modelo} & {fila.ET_real_modelo_mm_ano:.0f} & {fila.q_sim_mm_ano:.0f} & "
                      f"{fila.ET_modelo_sobre_ETp:.2f} & {fila.dif_vs_P_menos_q_mm:+.0f} & {fila.dif_vs_budyko_fu_mm:+.0f} & "
                      f"{fila.dif_vs_productos_T2_mm:+.0f} \\\\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_et_modelos", lineas)


def tabla_parametros():
    m1 = leer_valores(RES / "m1" / "calibracion_v1.csv")
    lineas = [r"\begin{tabular}{lrrrrrrrr}", r"\toprule",
              r"Configuraci\'on & FC (mm) & $\beta$ & LP & PERC (mm/d) & $k_1$ (1/d) & $k_2$ (1/d) & $n$ & $k_{Nash}$ (d) \\",
              r"\midrule",
              f"M1 V1 & \\multicolumn{{8}}{{l}}{{$S_c$ = {float(m1['Sc_mm']):.1f} mm; $k$ = {float(m1['k_dia']):.3f} 1/d "
              f"(residencia $1/k$ = {float(m1['tau_dias']):.1f} d)}} \\\\"]
    for rotulo, clave, _, _ in CONFIGS_M2:
        c = leer_valores(RES / "m2" / f"calibracion_{clave}.csv")
        n = numero(c["n_nash"], 2) if "n_nash" in c else "--"
        k = numero(c["k_nash"], 3) if "k_nash" in c else "--"
        lineas.append(f"{rotulo} & {float(c['FC']):.0f} & {float(c['beta']):.2f} & {float(c['LP']):.2f} & "
                      f"{float(c['PERC']):.2f} & {float(c['k1']):.3f} & {float(c['k2']):.4f} & {n} & {k} \\\\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_parametros", lineas)


def tabla_metricas():
    lineas = [r"\begin{tabular}{llrrrrr|lrrrrr}", r"\toprule",
              r"& \multicolumn{6}{c|}{Calibraci\'on} & \multicolumn{6}{c}{Validaci\'on} \\",
              r"Config. & bloque & NSE & KGE & PBIAS & MAE & logNSE & bloque & NSE & KGE & PBIAS & MAE & logNSE \\",
              r"\midrule"]
    m1 = leer_valores(RES / "m1" / "calibracion_v1.csv")
    lineas.append("M1 V1 & A 1999--2010 & " + " & ".join(numero(m1[f"A_{m}"], d) for m, d in
                  [("NSE", 2), ("KGE", 2), ("PBIAS_pct", 1), ("MAE_mm_dia", 2), ("logNSE", 2)]) +
                  " & B 2011--2022 & " + " & ".join(numero(m1[f"B_{m}"], d) for m, d in
                  [("NSE", 2), ("KGE", 2), ("PBIAS_pct", 1), ("MAE_mm_dia", 2), ("logNSE", 2)]) + r" \\")
    metricas = [("NSE", 2), ("KGE", 2), ("PBIAS_pct", 1), ("MAE_mm_dia", 2), ("logNSE", 2)]
    for rotulo, clave, bloque_cal, bloque_val in CONFIGS_M2:
        c = leer_valores(RES / "m2" / f"calibracion_{clave}.csv")
        cal = " & ".join(numero(c[f"cal_{m}"], d) for m, d in metricas)
        val = " & ".join(numero(c[f"val_{m}"], d) if f"val_{m}" in c else "--" for m, d in metricas)
        lineas.append(f"{rotulo} & {bloque_cal} & {cal} & {bloque_val} & {val} \\\\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_metricas", lineas)


def tabla_picos():
    """Sesgo por grupo de percentil del caudal observado (17_diagnostico_m2_v1.py), M1 y M2 V1."""
    perc = pd.read_csv(RES / "m2" / "diagnostico_V1_percentiles.csv")
    grupos = list(dict.fromkeys(perc.grupo))
    lineas = [r"\begin{tabular}{lrrrr}", r"\toprule",
              r"Grupo de d\'ias (seg\'un $q$ observado) & M1 A & M2 A & M1 B & M2 B \\", r"\midrule"]
    for grupo in grupos:
        celdas = []
        for bloque, modelo in [("A", "M1"), ("A", "M2"), ("B", "M1"), ("B", "M2")]:
            fila = perc[(perc.grupo == grupo) & (perc.bloque == bloque) & (perc.modelo == modelo)]
            celdas.append(f"{fila.sim_sobre_obs_medio.iloc[0]:.2f}")
        lineas.append(f"{grupo} & " + " & ".join(celdas) + r" \\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_picos", lineas)


def tabla_sensibilidad():
    m2 = pd.read_csv(RES / "m2" / "sensibilidad_m2.csv")
    m1 = pd.read_csv(RES / "m1" / "sensibilidad_m1.csv")
    lineas = [r"\begin{tabular}{llrrrrr}", r"\toprule",
              r"Modelo & Perturbaci\'on & $\Delta q$ medio & $\Delta$ caudal alto & $\Delta$ caudal bajo & $\Delta$ ET real & Elasticidad \\",
              r" & & (\%) & (Q5 exc., \%) & (Q95 exc., \%) & (\%) & de $q$ \\", r"\midrule"]
    for modelo, tabla in [("M1 V1", m1), ("M2 V1", m2)]:
        for _, fila in tabla[tabla.perturbacion != "base"].iterrows():
            elasticidad = f"{fila.elasticidad_q:.2f}" if fila.perturbacion in ("P", "ETp") else "--"
            lineas.append(f"{modelo} & {fila.perturbacion} $\\times${fila.factor:g} & {fila.d_q_medio_pct:+.1f} & "
                          f"{fila.d_Q5_excedencia_alto_pct:+.1f} & {fila.d_Q95_excedencia_bajo_pct:+.1f} & "
                          f"{fila.d_ET_real_pct:+.1f} & {elasticidad} \\\\")
        lineas.append(r"\midrule")
    lineas[-1] = r"\bottomrule"
    lineas.append(r"\end{tabular}")
    escribir("tab_sensibilidad", lineas)


def tabla_equifinalidad():
    r2k = leer_valores(RES / "m2" / "equifinalidad_resumen.csv")
    r200k = leer_valores(RES / "m2" / "equifinalidad_resumen_200k.csv")
    lineas = [r"\begin{tabular}{lrrrr|rrrr}", r"\toprule",
              r"& \multicolumn{4}{c|}{2000 juegos (oficial, H17)} & \multicolumn{4}{c}{200\,000 juegos (robustez, D-M2c)} \\",
              r"Par\'ametro & IQR/rango & m\'in--m\'ax/rango & m\'in & m\'ax & IQR/rango & m\'in--m\'ax/rango & m\'in & m\'ax \\",
              r"\midrule"]
    for p, d in [("FC", 0), ("beta", 2), ("LP", 2), ("PERC", 2), ("k1", 3), ("k2", 3)]:
        celdas = []
        for r in (r2k, r200k):
            celdas += [numero(r[f"{p}_IQR_sobre_rango"], 2), numero(r[f"{p}_minmax_sobre_rango"], 2),
                       numero(r[f"{p}_min"], d), numero(r[f"{p}_max"], d)]
        nombre = r"$\beta$" if p == "beta" else p.replace("k1", "$k_1$").replace("k2", "$k_2$")
        lineas.append(f"{nombre} & " + " & ".join(celdas) + r" \\")
    lineas.append(r"\midrule")
    lineas.append(f"Aceptables & \\multicolumn{{4}}{{l|}}{{{int(float(r2k['aceptables']))} de "
                  f"{int(float(r2k['validos_k2_menor_k1']))} v\\'alidos ({float(r2k['aceptables_pct_de_validos']):.1f} \\%)}} & "
                  f"\\multicolumn{{4}}{{l}}{{{int(float(r200k['aceptables']))} de {int(float(r200k['validos_k2_menor_k1']))} "
                  f"v\\'alidos ({float(r200k['aceptables_pct_de_validos']):.1f} \\%)}} \\\\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_equifinalidad", lineas)


def tabla_envolventes():
    r2k = leer_valores(RES / "m2" / "equifinalidad_resumen.csv")
    r200k = leer_valores(RES / "m2" / "equifinalidad_resumen_200k.csv")
    lineas = [r"\begin{tabular}{lrrrr}", r"\toprule",
              r"Variable & 5--95 \% diario & 5--95 \% media de B & m\'in--m\'ax diario & m\'in--m\'ax media de B \\",
              r"\midrule"]
    for etiqueta, r in [("2000 juegos", r2k), ("200\\,000 juegos", r200k)]:
        lineas.append(f"\\multicolumn{{5}}{{l}}{{\\emph{{{etiqueta}}}}} \\\\")
        for v in ("q", "ET", "SM"):
            lineas.append(f"\\quad {v} & {float(r[f'{v}_p05p95_ancho_rel_diario']):.2f} & "
                          f"{float(r[f'{v}_media_B_p05p95_ancho_rel']):.2f} & {float(r[f'{v}_ancho_rel_diario']):.2f} & "
                          f"{float(r[f'{v}_media_B_ancho_rel']):.2f} \\\\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_envolventes", lineas)


def tabla_almacenamientos_mes():
    """Ciclo medio mensual de forzantes, caudal y almacenamientos de M2 V1 en 1999-2022 (sin el calentamiento).

    Sirve para justificar el ano calendario con todos los almacenamientos (retroalimentacion de la T2): si el minimo
    de agua guardada en la cuenca cae a comienzos del ano, el ano calendario empieza cerca del minimo, como un ano
    hidrologico. El q observado se promedia solo en los dias con dato.
    """
    m2 = pd.read_csv(RES / "m2" / "m2_V1_diaria.csv", parse_dates=["fecha"], index_col="fecha").loc["1999-01-01":]
    m2["total"] = m2.SM + m2.U + m2.L  # agua total guardada en los tres tanques
    por_mes = m2.groupby(m2.index.month)[["P", "ETp", "E", "q_obs", "q", "SM", "U", "L", "total"]].mean()
    anomalia_total = por_mes.total - por_mes.total.mean()  # cuanto mas (o menos) agua guarda la cuenca que en promedio
    nombres = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    lineas = [r"\begin{tabular}{lrrrrrrrrr}", r"\toprule",
              r"Mes & $P$ & $ET_p$ & $E$ & $q$ obs. & $q$ sim. & SM & U & L & SM+U+L (anomal\'ia) \\",
              r" & \multicolumn{5}{c}{mm/d\'ia} & \multicolumn{4}{c}{mm} \\", r"\midrule"]
    for mes, fila in por_mes.iterrows():
        lineas.append(f"{nombres[mes - 1]} & {fila.P:.1f} & {fila.ETp:.1f} & {fila.E:.1f} & {fila.q_obs:.1f} & {fila.q:.1f} & "
                      f"{fila.SM:.0f} & {fila.U:.1f} & {fila.L:.1f} & {anomalia_total[mes]:+.0f} \\\\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_almacenamientos_mes", lineas)


def tabla_firmas():
    """Firmas hidrologicas 6.1 en validacion B, solo dias con Q (codigo/26_firmas_hidrologicas.py), con error relativo."""
    firmas = pd.read_csv(RES / "firmas" / "firmas_resumen.csv").set_index("serie")
    filas = [("Q5, caudal alto (mm/d\\'ia)", "Q5_mm_dia", 2, True), ("Q50 (mm/d\\'ia)", "Q50_mm_dia", 2, True),
             ("Q95, caudal bajo (mm/d\\'ia)", "Q95_mm_dia", 2, True),
             ("M\\'aximo anual, mediana (mm/d\\'ia)", "max_anual_mediano_mm_dia", 1, True),
             ("$C = q/P$", "coef_escorrentia", 3, False), ("$k$ de recesi\\'on, mediana de $q(t+1)/q(t)$", "k_recesion_dia", 3, False),
             ("BFI, filtro Lyne--Hollick", "BFI_filtro_LH", 3, False), ("Tanque lento / $q$ del modelo", "lento_sobre_q_modelo", 3, False)]
    series = ["Observado", "M1 V1", "M2 V1", "M2 Nash"]
    lineas = [r"\begin{tabular}{lrrrr}", r"\toprule", "Firma & " + " & ".join(series) + r" \\", r"\midrule"]
    for rotulo, col, d, con_error in filas:
        celdas = []
        for serie in series:
            valor = firmas.loc[serie, col]
            if pd.isna(valor):
                celdas.append("--")
                continue
            texto = f"{valor:.{d}f}"
            if con_error and serie != "Observado":
                texto += f" ({firmas.loc[serie, col + '_err_pct']:+.0f}\\,\\%)"
            celdas.append(texto)
        lineas.append(rotulo + " & " + " & ".join(celdas) + r" \\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_firmas", lineas)


def tabla_semillas():
    """Robustez a la semilla de V1 (hallazgo H3 de la auditoria, codigo/25_semillas_v1.py)."""
    filas = []
    m1 = leer_valores(RES / "m1" / "calibracion_v1.csv")
    filas.append(("M1", "20261205 (oficial)", f"$S_c$ {float(m1['Sc_mm']):.2f}; $k$ {float(m1['k_dia']):.4f}", float(m1["A_NSE"]), float(m1["B_NSE"])))
    for semilla in (20261211, 20261212):
        r = pd.read_csv(RES / "auditoria" / f"semillas_v1_m1_{semilla}.csv").iloc[0]
        filas.append(("M1", str(semilla), f"$S_c$ {r.Sc:.2f}; $k$ {r.k:.4f}", r.NSE_A, r.NSE_B))
    m2 = leer_valores(RES / "m2" / "calibracion_V1.csv")
    filas.append(("M2", "20261206 (oficial)", f"FC {float(m2['FC']):.1f}; $\\beta$ {float(m2['beta']):.3f}; $k_1$ {float(m2['k1']):.4f}",
                  float(m2["cal_NSE"]), float(m2["val_NSE"])))
    for semilla in (20261211, 20261212):
        r = pd.read_csv(RES / "auditoria" / f"semillas_v1_m2_{semilla}.csv").iloc[0]
        filas.append(("M2", str(semilla), f"FC {r.FC:.1f}; $\\beta$ {r.beta:.3f}; $k_1$ {r.k1:.4f}", r.NSE_A, r.NSE_B))
    lineas = [r"\begin{tabular}{lllrr}", r"\toprule", r"Modelo & Semilla & Par\'ametros & NSE A & NSE B \\", r"\midrule"]
    lineas += [f"{a} & {b} & {c} & {d:.6f} & {e:.4f} \\\\" for a, b, c, d, e in filas]
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_semillas", lineas)


def tabla_eventos_m1():
    """Balance de masa de M1 por bloque y por evento (codigo/27_balance_eventos_m1.py, D-M1g: sin eventos en 1998)."""
    bloques = pd.read_csv(RES / "m1" / "balance_bloques_m1.csv")
    eventos = pd.read_csv(RES / "m1" / "balance_eventos_m1.csv")
    lineas = [r"\begin{tabular}{lrrrrrrrr}", r"\toprule",
              r"Bloque o evento (d\'ia pico) & $P$ & $E$ & $q$ & $\Delta S$ & residuo & $q/P$ & $q$ pico sim. & $q$ pico obs. \\",
              r" & \multicolumn{5}{c}{mm} & & \multicolumn{2}{c}{mm/d\'ia} \\", r"\midrule"]
    for _, b in bloques.iterrows():
        lineas.append(f"{b.bloque} & {b.P_mm:.0f} & {b.E_mm:.0f} & {b.q_mm:.0f} & {b.dS_mm:+.1f} & {b.residuo_acumulado_mm:.0e} & "
                      f"{b.q_mm / b.P_mm:.2f} & & \\\\")
    lineas.append(r"\midrule")
    for _, e in eventos.iterrows():
        lineas.append(f"{e.dia_pico} & {e.P_mm:.0f} & {e.E_mm:.1f} & {e.q_mm:.1f} & {e.dS_mm:+.1f} & {abs(e.residuo_acumulado_mm):.0e} & "
                      f"{e.q_sobre_P:.2f} & {e.q_pico_sim_mm_dia:.1f} & {e.q_pico_obs_mm_dia:.1f} \\\\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_eventos_m1", lineas)


def tabla_pruebas():
    pruebas = pd.read_csv(RES / "pruebas" / "tabla_pruebas_fisicas.csv")
    lineas = [r"\begin{tabular}{p{0.7cm}p{3.0cm}p{3.4cm}p{3.4cm}p{3.6cm}p{0.6cm}}", r"\toprule",
              r"Modelo & Prueba & Entradas & Esperado & Obtenido & Cumple \\", r"\midrule"]

    def tex(texto):
        return str(texto).replace("%", r"\%").replace("_", r"\_").replace("^", r"\^{}").replace("|", r"$|$")

    for _, fila in pruebas.iterrows():
        lineas.append(" & ".join(tex(fila[c]) for c in ["modelo", "prueba", "entradas", "esperado", "obtenido", "cumple"])
                      + r" \\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_pruebas", lineas)


# --- Parte de Andrea Gomez Mahecha (F3 suelos, M4a/M4b, actividad 4, F8): solo se leen sus CSV ---

def tabla_suelos():
    suelos = pd.read_csv(RES / "suelos" / "suelos_unidades_fonce.csv")
    lineas = [r"\begin{tabular}{llrrrrrrr}", r"\toprule",
              r"Unidad & Nombre & \'Area (km$^2$) & Arena (\%) & Arcilla (\%) & SOC (g/kg) & AWC$_{60}$ & AWC$_{100}$ & AWC$_{200}$ \\",
              r"\midrule"]
    for _, fila in suelos.iterrows():
        es_total = fila.unidad_id.endswith("_total")
        unidad = "Cuenca" if es_total else fila.unidad_id.replace("_", r"\_")
        nombre = "Ponderada por \\'area" if es_total else fila.nombre
        if es_total:
            lineas.append(r"\midrule")
        lineas.append(f"{unidad} & {nombre} & {fila.area_km2:.1f} & {fila.sand_pct:.1f} & {fila.clay_pct:.1f} & "
                      f"{fila.soc_g_kg:.1f} & {fila.awc_60cm_mm:.1f} & {fila.awc_100cm_mm:.1f} & {fila.awc_200cm_mm:.1f} \\\\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_suelos", lineas)


def tabla_m4():
    """Metricas de M2, M4a y M4b en calibracion A y validacion B (configuraciones con un FC propio)."""
    base = pd.read_csv(RES / "m4" / "comparacion_m2_m4a_m4b.csv")
    lam = pd.read_csv(RES / "m4" / "comparacion_m4b_lambda_vs_m4a_hom.csv")
    filas = pd.concat([base[base.modelo.isin(["M2_V1", "M2_NASH", "M4a_V1", "M4a_NASH", "M4b_V1"])],
                       lam[lam.modelo.isin(["M4b_lambda_V1", "M4b_lambda_hom_FC"])]])
    rotulos = {"M2_V1": "M2 V1", "M2_NASH": "M2 Nash", "M4a_V1": "M4a V1", "M4a_NASH": "M4a Nash",
               "M4b_V1": "M4b a priori (FC$_i$ = AWC$_{200,i}$)", "M4b_lambda_V1": "M4b con $\\lambda^*$ (FC$_i = \\lambda$ AWC$_i$)",
               "M4b_lambda_hom_FC": "Igual a M4b $\\lambda^*$ con FC homog\\'eneo"}
    lineas = [r"\begin{tabular}{lrrrrrrr}", r"\toprule",
              r"Configuraci\'on & NSE A & NSE B & log-NSE B & KGE B & PBIAS B (\%) & ET (mm/a\~no) & $q_b/q$ \\", r"\midrule"]
    for _, fila in filas.iterrows():
        lineas.append(f"{rotulos[fila.modelo]} & {fila.A_NSE:.3f} & {fila.B_NSE:.3f} & {fila.B_logNSE:.3f} & {fila.B_KGE:.3f} & "
                      f"{fila.B_PBIAS_pct:+.1f} & {fila.E_mm_ano:.0f} & {fila.qb_sobre_q:.2f} \\\\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_m4", lineas)


def tabla_act4():
    act4 = pd.read_csv(RES / "actividad4" / "comparacion_act4_suelos_y_oat.csv")
    elegidos = ["Andisol_profundo_cabecera", "Arcilloso_somero_intercuenca", "OAT_FC_150", "OAT_FC_650",
                "OAT_PERC_0.5", "OAT_PERC_6.0"]
    act4 = act4[act4.escenario.isin(elegidos)]
    lineas = [r"\begin{tabular}{lrrrrrrrr}", r"\toprule",
              r"Escenario & FC (mm) & PERC (mm/d) & $Q$ & $E$ & $q_b/q$ & $q_{max}$ & $q_{95}$ & $q_{5}$ \\", r"\midrule"]
    for _, fila in act4.iterrows():
        nombre = fila.escenario.replace("_", " ")
        lineas.append(f"{nombre} & {fila.FC_mm:.0f} & {fila.PERC_mm_d:.1f} & {fila.Q_mm_ano:.0f} & {fila.E_mm_ano:.0f} & "
                      f"{fila.qb_sobre_q:.2f} & {fila.q_max_mm_d:.1f} & {fila.q_p95_mm_d:.2f} & {fila.q_p05_mm_d:.2f} \\\\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_act4", lineas)


def tabla_f8_balances():
    bal = pd.read_csv(RES / "f8" / "balances_episodios_f8.csv")
    lineas = [r"\begin{tabular}{llrrrrrrrrr}", r"\toprule",
              r"Episodio & Modelo & $P$ & $E$ & $Q$ & $\Delta SM$ & $\Delta U$ & $\Delta L$ & $\Delta T$ & $\Delta S$ & Residuo \\",
              r"\midrule"]
    for _, fila in bal.iterrows():
        episodio = {"1": "H\\'umedo", "2": "Seco", "3": "Transici\\'on"}[fila.episodio_id[0]]
        modelo = fila.modelo.replace("_NASH", " Nash").replace("_lambda_V1", " $\\lambda^*$")
        lineas.append(f"{episodio} & {modelo} & {fila.P_mm:.0f} & {fila.E_mm:.0f} & {fila.Q_mm:.0f} & {fila.dSM_mm:.1f} & "
                      f"{fila.dSUZ_mm:.1f} & {fila.dSLZ_mm:.1f} & {fila.dT_mm:.1f} & {fila.dS_total_mm:.1f} & "
                      f"{fila.residuo_mm:.0e} \\\\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_f8_balances", lineas)



def tabla_auditoria_m4():
    """Pruebas de la auditoria 3B.3 extendidas a M4a/M4b (filas con riesgo = M4 en el CSV del script 24)."""
    audit = pd.read_csv(RES / "auditoria" / "auditoria_3B3.csv")
    audit = audit[audit.riesgo == "M4"]

    def tex(texto):
        return str(texto).replace("%", r"\%").replace("_", r"\_").replace("|", r"$|$").replace(">=", r"$\geq$").replace("<=", r"$\leq$")

    lineas = [r"\begin{tabular}{p{6.2cm}p{8.0cm}p{0.7cm}}", r"\toprule", r"Prueba & Cifra & Cumple \\", r"\midrule"]
    for _, fila in audit.iterrows():
        lineas.append(f"{tex(fila.prueba)} & {tex(fila.cifra)} & {tex(fila.cumple)} \\\\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    escribir("tab_auditoria_m4", lineas)


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    tabla_balance()
    tabla_et_modelos()
    tabla_parametros()
    tabla_metricas()
    tabla_picos()
    tabla_sensibilidad()
    tabla_equifinalidad()
    tabla_envolventes()
    tabla_almacenamientos_mes()
    tabla_firmas()
    tabla_semillas()
    tabla_eventos_m1()
    tabla_pruebas()
    tabla_suelos()
    tabla_m4()
    tabla_act4()
    tabla_f8_balances()
    tabla_auditoria_m4()

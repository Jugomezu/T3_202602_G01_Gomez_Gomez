"""Auditoria del codigo del agente (enunciado T3, seccion 3B.3): una prueba por riesgo, con su cifra.

La escribio y corrio una sesion de Claude distinta de las que programaron M1 y M2 (regla 3B.3). No calibra nada:
solo vuelve a simular con los parametros YA guardados en resultados/ y revisa archivos, mascaras y series.

  R1  el simulador no usa Q observado            -> simular con Q en blanco y con Q permutado: q identico
  R2  mismo simulador en calibracion y validacion -> re-simular con los parametros guardados y recalcular la metrica
  R3  validacion no entra a la calibracion        -> las mascaras de calentamiento, calibracion y validacion no se cruzan
  R4  recortes silenciosos de estados             -> estados >= 0, SM <= FC, y una mutacion con error de masa se detecta
  R5  balance no tautologico                      -> balance por compartimento desde los CSV guardados (no en memoria),
                                                     continuidad S_ini(t) = S(t-1) y flujos recalculados con la ecuacion
  R6  ecuaciones sin modificar                    -> caso base del Lab (3A.3) a mano contra paso_m1
  R9  unidades                                    -> q = 86.4 Q / A a mano en un dia, y ETp contra la T2

M4  M4a y M4b (Andrea Gomez Mahecha), agregado al unir su rama (13 dic) por una sesion que no programo M4:
    pesos = areas, forzantes de las unidades suman la de la cuenca, sin Q en el simulador, re-simulacion contra
    series y metricas guardadas, lambda calibrado solo en el bloque A, estados fisicos y balance por unidad desde el CSV.

IP  intervalo de prediccion de M2 con Nash (codigo 40, H24, D-IP1), agregado por una sesion que no lo programo:
    error ajustado solo en A, aceptables por NSE en A, AR(1) del Montecarlo, log y percentiles, cobertura
    recalculada desde el CSV diario, cobertura por año y orden de commits de H24.

R7 (datos) y R8 (rangos y semillas) se revisan con git y SHA-256; estan en auditoria/auditoria_F4.md.

Uso: python codigo/24_auditoria_3B3.py
Salida: resultados/auditoria/auditoria_3B3.csv (riesgo, prueba, cifra, cumple)
"""
import importlib
import inspect
import subprocess

import numpy as np
import pandas as pd

import forzantes as f
from balance import residuo_diario
from metricas import kge, metricas_todas, nse
from modelo_m1 import paso_m1, simular_m1
from modelo_m2 import PARAMETROS, paso_m2, simular_m2
from nash import simular_m2_nash, transitar

c13 = importlib.import_module("13_calibrar_m2")
RES = f.RAIZ / "resultados"
SALIDA = RES / "auditoria"
TOL_CSV_MM = 1e-5      # los CSV guardan 6 decimales: cada termino puede tener hasta 5e-7 mm de redondeo
EXPERIMENTOS_M2 = ["V1", "V2", "V3", "V4", "KGE"]
filas = []


def anotar(riesgo, prueba, cifra, cumple):
    filas.append({"riesgo": riesgo, "prueba": prueba, "cifra": cifra, "cumple": "si" if cumple else "NO"})
    print(f"[{riesgo}] {'OK ' if cumple else 'NO '} {prueba}: {cifra}")


def leer_calibracion(nombre):
    """Lee calibracion_X.csv (una columna 'valor') y devuelve un dict con numeros donde se pueda."""
    s = pd.read_csv(RES / nombre, index_col=0)["valor"]
    return s.to_dict()          # se leen como texto; cada uso los pasa a float


def forzantes():
    return pd.read_csv(RES / "forzantes/forzantes_cuenca_diaria.csv", parse_dates=["fecha"], index_col="fecha")


def par_m2(cal):
    return {p: float(cal[p]) for p in PARAMETROS}


def simular_m1_cal(fz, cal):
    return simular_m1(fz.P, fz.ETp, k=float(cal["k_dia"]), Sc=float(cal["Sc_mm"]))


def simular_m2_cal(fz, cal):
    par = par_m2(cal)
    return simular_m2(fz.P, fz.ETp, par, **c13.iniciales(par))


def simular_nash_cal(fz, cal):
    par = par_m2(cal)
    return simular_m2_nash(fz.P, fz.ETp, par, float(cal["n_nash"]), float(cal["k_nash"]), **c13.iniciales(par))


# ---------------------------------------------------------------- R1: Q observado no entra al simulador
def riesgo_1(fz):
    # 1a. Ninguna funcion del modelo tiene un argumento de caudal
    firmas = {fn.__name__: list(inspect.signature(fn).parameters)
              for fn in (paso_m1, simular_m1, paso_m2, simular_m2, simular_m2_nash, c13.iniciales)}
    con_q = {n: a for n, a in firmas.items() if any("obs" in x or x in ("Q", "q") for x in a)}
    anotar("R1", "argumentos de caudal en paso/simular/iniciales", f"{len(con_q)} funciones con argumento de caudal",
           not con_q)

    # 1b. Q en blanco y Q permutado: la simulacion tiene que salir identica, bit a bit
    rng = np.random.default_rng(3)
    fz_blanco = fz.assign(q_obs=np.nan)
    fz_perm = fz.assign(q_obs=rng.permutation(fz.q_obs.values))
    casos = {"M1 V1": (simular_m1_cal, leer_calibracion("m1/calibracion_v1.csv"), "q"),
             "M2 V1": (simular_m2_cal, leer_calibracion("m2/calibracion_V1.csv"), "q"),
             "M2 Nash": (simular_nash_cal, leer_calibracion("m2/calibracion_NASH.csv"), "q_t")}
    for nombre, (sim, cal, col) in casos.items():
        base = sim(fz, cal)[col].to_numpy()
        dif = max(np.abs(sim(fz_blanco, cal)[col].to_numpy() - base).max(),
                  np.abs(sim(fz_perm, cal)[col].to_numpy() - base).max())
        anotar("R1", f"{nombre}: q con Q obs en blanco y permutado", f"max |dif| = {dif:.1e} mm/dia", dif == 0)


# ---------------------------------------------------------------- R2: mismo simulador, misma metrica
def riesgo_2(fz):
    casos = [("M1 V1", "m1/calibracion_v1.csv", "m1/m1_v1_diaria.csv", simular_m1_cal, "q", "A_NSE", "B_NSE", "V1", nse)]
    for exp in EXPERIMENTOS_M2:
        casos.append((f"M2 {exp}", f"m2/calibracion_{exp}.csv", f"m2/m2_{exp}_diaria.csv", simular_m2_cal, "q",
                      f"cal_{'KGE' if exp == 'KGE' else 'NSE'}", f"val_{'KGE' if exp == 'KGE' else 'NSE'}", exp,
                      kge if exp == "KGE" else nse))
    casos.append(("M2 Nash", "m2/calibracion_NASH.csv", "m2/m2_NASH_diaria.csv", simular_nash_cal, "q_t",
                  "cal_NSE", "val_NSE", "V1", nse))
    for nombre, f_cal, f_dia, sim, col, clave_cal, clave_val, exp, metrica in casos:
        cal = leer_calibracion(f_cal)
        en_cal, en_val = c13.mascaras(exp, fz.index, fz.P)
        q_sim = sim(fz, cal)[col].to_numpy()
        m_cal = metrica(q_sim[en_cal], fz.q_obs.to_numpy()[en_cal])
        m_val = metrica(q_sim[en_val], fz.q_obs.to_numpy()[en_val])
        guardada = pd.read_csv(RES / f_dia, parse_dates=["fecha"], index_col="fecha")[col].to_numpy()
        dif_serie = np.abs(guardada - q_sim).max()
        dif_metricas = max(abs(m_cal - float(cal[clave_cal])), abs(m_val - float(cal[clave_val])))
        anotar("R2", f"{nombre}: metrica de cal y val re-simulando con los parametros guardados",
               f"{clave_cal} {float(cal[clave_cal]):.4f} vs {m_cal:.4f}; {clave_val} {float(cal[clave_val]):.4f} vs "
               f"{m_val:.4f}; max |dif| = {dif_metricas:.1e}; serie guardada vs re-simulada {dif_serie:.1e} mm/dia",
               dif_metricas < 1e-9 and dif_serie < 1e-6)


# ---------------------------------------------------------------- R3: mascaras que no se cruzan
def riesgo_3(fz):
    calentamiento = fz.index <= c13.CALENTAMIENTO_FIN
    for exp in EXPERIMENTOS_M2:
        en_cal, en_val = c13.mascaras(exp, fz.index, fz.P)
        cruce = int((en_cal & en_val).sum())
        con_cal = int((en_cal & calentamiento).sum()) + int((en_val & calentamiento).sum())
        dias_q = int((en_cal & fz.q_obs.notna()).sum()), int((en_val & fz.q_obs.notna()).sum())
        texto = f"cal y val: {cruce} dias en comun; calentamiento dentro: {con_cal}; dias con Q cal/val = {dias_q}"
        if exp in ("V3", "V4"):
            hum, sec = c13.anos_humedos_secos(fz.P)
            texto += f"; humedos {hum}; secos {sec}; en comun {len(set(hum) & set(sec))}"
        anotar("R3", f"mascaras de {exp} (M1 V1 y Nash usan las de V1)", texto, cruce == 0 and con_cal == 0)
    # V3/V4 ordenan los anos por P (forzante); si se ordenaran por Q observado seria usar la respuesta para partir
    fuente = inspect.getsource(c13.anos_humedos_secos)
    anotar("R3", "V3/V4 parten los anos con P y no con Q", f"'q_obs' en anos_humedos_secos: {'q_obs' in fuente}",
           "q_obs" not in fuente)


# ---------------------------------------------------------------- R4 y R5: recortes y balance desde los CSV
def riesgo_4_5(fz):
    # --- M1
    cal1 = leer_calibracion("m1/calibracion_v1.csv")
    d1 = pd.read_csv(RES / "m1/m1_v1_diaria.csv", parse_dates=["fecha"], index_col="fecha")
    S_ini = np.r_[0.0, d1.S.to_numpy()[:-1]]
    r1 = residuo_diario([d1.P.to_numpy()], [d1.E.to_numpy(), d1.q.to_numpy()], S_ini, d1.S.to_numpy())
    salto = np.abs(d1.S_ini.to_numpy() - S_ini).max()
    cierre_total = d1.P.sum() - d1.E.sum() - d1.q.sum() - (d1.S.iloc[-1] - 0.0)
    anotar("R5", "M1 V1: P - E - q - dS desde el CSV (S0 = 0, S del dia anterior)",
           f"max |residuo| = {np.abs(r1).max():.1e} mm/dia; 25 anos: {cierre_total:.1e} mm; "
           f"continuidad S_ini(t) - S(t-1) = {salto:.1e}", np.abs(r1).max() < TOL_CSV_MM and abs(cierre_total) < 1e-2)
    # flujos recalculados con la ecuacion del enunciado (3.1), con los estados guardados: no tautologico
    W = d1.S_ini + d1.P
    E_ec = np.minimum(W, d1.ETp * np.minimum(1, W / float(cal1["Sc_mm"])))
    q_ec = float(cal1["k_dia"]) * (W - E_ec)
    dif = max(np.abs(E_ec - d1.E).max(), np.abs(q_ec - d1.q).max())
    anotar("R5", "M1 V1: E y q recalculados con la ecuacion 3.1 y los estados guardados", f"max |dif| = {dif:.1e} mm/dia",
           dif < TOL_CSV_MM)
    anotar("R4", "M1 V1: estados y flujos >= 0", f"min S = {d1.S.min():.3g}, min E = {d1.E.min():.3g}, "
           f"min q = {d1.q.min():.3g} mm", min(d1.S.min(), d1.E.min(), d1.q.min()) >= 0)

    # --- M2 (V1-V4, KGE) y Nash: por compartimento
    for exp in EXPERIMENTOS_M2 + ["NASH"]:
        cal = leer_calibracion(f"m2/calibracion_{exp}.csv")
        d = pd.read_csv(RES / f"m2/m2_{exp}_diaria.csv", parse_dates=["fecha"], index_col="fecha")
        S0 = c13.iniciales(par_m2(cal))
        comp = {"SM": (["P"], ["R", "X", "E"], "SM", S0["SM0"]),
                "U": (["R", "X"], ["D", "qr"], "U", S0["U0"]),
                "L": (["D"], ["qb"], "L", S0["L0"])}
        if exp == "NASH":
            comp["T"] = (["qr"], ["qr_t"], "T", 0.0)
        peor = {}
        for c, (ent, sal, est, s0) in comp.items():
            S_fin = d[est].to_numpy()
            S_ini = np.r_[s0, S_fin[:-1]]
            r = residuo_diario([d[x].to_numpy() for x in ent], [d[x].to_numpy() for x in sal], S_ini, S_fin)
            peor[c] = np.abs(r).max()
        q_sal = "q_t" if exp == "NASH" else "q"
        almac = sum(d[c].to_numpy() for c in comp)
        almac_0 = S0["SM0"] + S0["U0"] + S0["L0"]
        total = d.P.sum() - d.E.sum() - d[q_sal].sum() - (almac[-1] - almac_0)
        q_suma = np.abs(d.qr + d.qb - d.q).max()
        texto = "; ".join(f"{c} {v:.1e}" for c, v in peor.items())
        anotar("R5", f"M2 {exp}: residuo por compartimento desde el CSV (mm/dia) y total 25 anos",
               f"{texto}; total {total:.1e} mm; |qr + qb - q| = {q_suma:.1e}",
               max(peor.values()) < TOL_CSV_MM and abs(total) < 1e-2 and q_suma < TOL_CSV_MM)
        # flujos con las ecuaciones de 3.2 desde los estados guardados del dia anterior
        p = par_m2(cal)
        SM, U, L = d.SM_ini, d.U_ini, d.L_ini
        R = d.P * (SM / p["FC"]) ** p["beta"]
        W = SM + d.P - R
        X = np.maximum(0, W - p["FC"])
        W = W - X
        E = np.minimum(W, d.ETp * np.minimum(1, W / (p["LP"] * p["FC"])))
        U_ast = U + R + X
        D = np.minimum(p["PERC"], U_ast)
        qr = p["k1"] * (U_ast - D)
        qb = p["k2"] * (L + D)
        dif = max(np.abs(a - d[b]).max() for a, b in [(R, "R"), (X, "X"), (E, "E"), (D, "D"), (qr, "qr"), (qb, "qb")])
        anotar("R5", f"M2 {exp}: R, X, E, D, qr, qb recalculados con las ecuaciones 3.2", f"max |dif| = {dif:.1e} mm/dia",
               dif < 1e-4)
        minimo = d[["SM", "U", "L", "R", "X", "E", "D", "qr", "qb"]].min().min()
        exceso_fc = (d.SM - p["FC"]).max()
        anotar("R4", f"M2 {exp}: estados y flujos >= 0 y SM <= FC sin recortar",
               f"min = {minimo:.3g} mm; max(SM - FC) = {exceso_fc:.3g} mm; dias con X > 0: {int((d.X > 0).sum())}",
               minimo >= 0 and exceso_fc <= 1e-6)

    # --- la prueba de balance si detecta un error de masa (mutacion): sin esto podria ser tautologica
    d = pd.read_csv(RES / "m2/m2_V1_diaria.csv", parse_dates=["fecha"], index_col="fecha")
    q_mal = d.qr * 1.01                                 # 1 % de flujo rapido "inventado" que ningun tanque pierde
    S_ini = np.r_[c13.iniciales(par_m2(leer_calibracion("m2/calibracion_V1.csv")))["U0"], d.U.to_numpy()[:-1]]
    r = residuo_diario([d.R.to_numpy(), d.X.to_numpy()], [d.D.to_numpy(), q_mal.to_numpy()], S_ini, d.U.to_numpy())
    anotar("R5", "mutacion: qr inflado 1 % en el tanque U (la prueba debe fallar)",
           f"max |residuo| = {np.abs(r).max():.2f} mm/dia (> tolerancia {TOL_CSV_MM:g})", np.abs(r).max() > TOL_CSV_MM)


# ---------------------------------------------------------------- R6: caso del Lab 4 / 3A.3 a mano
def riesgo_6():
    # caso base de 3A.3: S0 = 0, P = 50 mm, ETp = 2 mm/dia, k = 0.2, Sc = 100 mm. A mano (ecuaciones 3.1):
    # W = 0 + 50 = 50; E = min(50, 2 * min(1, 50/100)) = 1; q = 0.2 * (50 - 1) = 9.8; S = 50 - 1 - 9.8 = 39.2
    S, E, q = paso_m1(0.0, 50.0, 2.0, 0.2, 100.0)
    anotar("R6", "M1 dia 1 del caso base 3A.3 (a mano: E = 1, q = 9.8, S = 39.2 mm)",
           f"paso_m1: E = {E:.6g}, q = {q:.6g}, S = {S:.6g}", (E, q, S) == (1.0, 9.8, 39.2) or
           np.allclose((E, q, S), (1.0, 9.8, 39.2), atol=1e-12))
    # M2, un dia a mano con FC = 200, beta = 2, LP = 0.5, PERC = 2, k1 = 0.3, k2 = 0.05; SM = 100, U = 10, L = 50,
    # P = 40, ETp = 4:  R = 40 (100/200)^2 = 10; W = 100 + 40 - 10 = 130; X = 0; E = min(130, 4 min(1, 130/100)) = 4;
    # SM' = 126; U* = 10 + 10 + 0 = 20; D = 2; qr = 0.3 (20 - 2) = 5.4; U' = 12.6; L* = 52; qb = 2.6; L' = 49.4
    d = paso_m2(100.0, 10.0, 50.0, 40.0, 4.0, 200.0, 2.0, 0.5, 2.0, 0.3, 0.05)
    esperado = {"R": 10, "X": 0, "E": 4, "SM": 126, "D": 2, "qr": 5.4, "U": 12.6, "qb": 2.6, "L": 49.4, "q": 8.0}
    dif = max(abs(d[k] - v) for k, v in esperado.items())
    anotar("R6", "M2 un dia a mano (R 10, E 4, SM 126, D 2, qr 5.4, qb 2.6, q 8 mm)", f"max |dif| = {dif:.1e} mm", dif < 1e-12)


# ---------------------------------------------------------------- R9: unidades
def riesgo_9(fz):
    area_km2 = f.area_cuenca_km2()
    d = pd.read_csv(f.DATOS / "camels_col/Hydromet_data_24027010.txt", sep="\t")
    d.index = pd.to_datetime(d.Fecha, format="%d/%m/%Y")
    dia = pd.Timestamp("2005-11-24")                     # dia del caudal maximo del periodo (520 m3/s)
    Q_m3s = float(d.Caudal[dia])
    # a mano: 520 m3/s * 86 400 s/dia / (2 098.85e6 m2) * 1000 mm/m = 86.4 * 520 / 2098.85
    q_mano = 86.4 * Q_m3s / area_km2
    anotar("R9", f"q = 86.4 Q / A el {dia.date()} (Q = {Q_m3s:g} m3/s, A = {area_km2:.2f} km2)",
           f"a mano {q_mano:.4f} mm/dia; en forzantes {fz.q_obs[dia]:.4f}; en q_obs_mm() {f.q_obs_mm()[dia]:.4f}",
           abs(q_mano - fz.q_obs[dia]) < 1e-3)
    # ETp de la cuenca = promedio de los 6 puntos de la T2 con pesos de Voronoi; contra la ETo diaria de la T2
    eto = pd.read_csv(f.DATOS / "tarea2/eto_diaria_puntos.csv", parse_dates=["fecha"])
    tabla = eto.pivot(index="fecha", columns="punto", values="eto_mm")
    comun = fz.index.intersection(tabla.index)
    etp_anual = fz.ETp[comun].mean() * 365.25
    puntos_anual = (tabla.loc[comun].mean() * 365.25)
    dentro = puntos_anual.min() <= etp_anual <= puntos_anual.max()
    anotar("R9", "ETp de cuenca (mm/ano) dentro del rango de los 6 puntos ERA5-Land de la T2 (PM FAO-56)",
           f"cuenca {etp_anual:.0f}; puntos {puntos_anual.min():.0f}-{puntos_anual.max():.0f}; "
           f"dias comunes {len(comun)}; ETp media {fz.ETp.mean():.2f} mm/dia", dentro)
    recalculada = f.etp_cuenca().reindex(fz.index)
    dif = np.nanmax(np.abs(recalculada - fz.ETp))
    anotar("R9", "ETp guardada en forzantes vs recalculada desde datos/tarea2 (Voronoi)", f"max |dif| = {dif:.1e} mm/dia",
           dif < 1e-3)


# ---------------------------------------------------------------- M1: decisiones D-M1a a D-M1g contra el codigo
def decisiones_m1(fz):
    # D-M1a/D-M1b: P de pluviometros = Thiessen diario con las estaciones que tienen dato, sin Encino ni Pueblo Viejo
    P_pl, pesos = f.p_pluviometros(devolver_pesos=True)
    dif = np.nanmax(np.abs(P_pl.reindex(fz.index) - fz.P_pl))
    usadas = sorted({c for combo in pesos for c in combo})
    sin_excluidas = 24020040 not in usadas and 24020230 not in usadas
    pesos_completo = max(pesos.items(), key=lambda kv: len(kv[0]))[1][0]
    suma_max = max(abs(w.sum() - 1) for w, _ in pesos.values())
    anotar("D-M1a/b", "P_pl de forzantes = Thiessen diario recalculado; Encino y Pueblo Viejo fuera",
           f"max |dif| = {dif:.1e} mm/dia; {len(pesos)} combinaciones de estaciones; estaciones {usadas}; "
           f"max |suma pesos - 1| = {suma_max:.1e}; peso de Mamonal con las 6 = {pesos_completo.get(24020150, 0):.3f}",
           dif < 1e-3 and sin_excluidas and suma_max < 1e-6)
    # D-M1c: area calculada del poligono contra la tabla de la T1
    area_t1 = pd.read_csv(f.DATOS / "tarea1/areas_cuencas.csv").set_index("gauge_id").at[f.GAUGE, "area_km2"]
    anotar("D-M1c", "area geodesica del poligono contra la T1", f"{f.area_cuenca_km2():.3f} km2 vs T1 {area_t1} km2",
           abs(f.area_cuenca_km2() - area_t1) < 0.01)
    # D-M1d: offset del log-NSE comun y por debajo del caudal minimo observado
    from metricas import OFFSET_LOG_MM_DIA
    anotar("D-M1d", "offset del log-NSE", f"{OFFSET_LOG_MM_DIA} mm/dia; q_obs minimo {fz.q_obs.min():.3f} mm/dia",
           OFFSET_LOG_MM_DIA == 0.1 and OFFSET_LOG_MM_DIA < fz.q_obs.min())
    # D-M1e y D-M1f: bloques y configuracion de la evolucion diferencial tal como dice la decision
    c10 = importlib.import_module("10_calibrar_m1")
    config = (c10.SEMILLA, c10.POBLACION_POR_PARAMETRO, c10.GENERACIONES_MAX, c10.TOLERANCIA, c10.BLOQUE_A, c10.BLOQUE_B)
    esperada = (20261205, 15, 300, 1e-8, ("1999-01-01", "2010-12-31"), ("2011-01-01", "2022-12-31"))
    sint = leer_calibracion("m1/calibracion_v1_sintetico.csv")
    anotar("D-M1e/f", "bloques y evolucion diferencial de 10_calibrar_m1.py iguales a la decision; prueba sintetica",
           f"config igual: {config == esperada}; sintetico Sc {float(sint['Sc_mm']):.4f} (60), k {float(sint['k_dia']):.6f} "
           f"(0.08), {sint['generaciones']} generaciones, {sint['simulaciones']} simulaciones",
           config == esperada and abs(float(sint["Sc_mm"]) - 60) < 0.01 and abs(float(sint["k_dia"]) - 0.08) < 1e-5)
    # D-M1g: los eventos del script 27 son los 10 dias de mayor P separados >= 10 dias, ventana -2/+7
    ev = pd.read_csv(RES / "m1/balance_eventos_m1.csv", parse_dates=["dia_pico", "inicio", "fin"])
    picos = []
    for pos in np.argsort(-fz.P.to_numpy()):          # mismo criterio escrito de nuevo, sin importar el script 27
        if fz.index[pos] <= pd.Timestamp(c13.CALENTAMIENTO_FIN):      # ningun pico en el calentamiento (Juan, 2026-12-13)
            continue
        if all(abs(pos - o) >= 10 for o in picos):
            picos.append(int(pos))
        if len(picos) == 10:
            break
    mis_picos = sorted(fz.index[picos])
    ventana_ok = ((ev.dia_pico - ev.inicio).dt.days.eq(2) & (ev.fin - ev.dia_pico).dt.days.eq(7)).all()
    en_1998 = int((ev.dia_pico.dt.year == 1998).sum())
    anotar("D-M1g", "eventos del script 27 = 10 dias de mayor P de 1999-2022 (>= 10 dias entre si), ventana -2/+7",
           f"mismos dias pico: {list(ev.dia_pico) == mis_picos}; ventanas -2/+7: {ventana_ok}; eventos en 1998 "
           f"(calentamiento): {en_1998}; cierre max {ev.residuo_max_abs_mm.max():.1e} mm/dia",
           list(ev.dia_pico) == mis_picos and ventana_ok and en_1998 == 0)


# ---------------------------------------------------------------- M4a y M4b (Andrea Gomez Mahecha)
def auditoria_m4(fz):
    m4 = importlib.import_module("36_modelos_m4a_m4b")
    cob = pd.read_csv(RES / "m4/coberturas_mapbiomas_unidades.csv", dtype={"unidad_id": str})
    forz_u = pd.read_csv(RES / "forzantes_unidades/forzantes_diarias_unidades.csv", parse_dates=["fecha"],
                         dtype={"unidad_id": str})

    # Pesos: A_i / A con el area del poligono de la cuenca (2098.85 km2), y suman 1
    area_total_km2 = f.area_cuenca_km2()
    dif_peso = float(np.abs(cob.peso - cob.area_km2 / area_total_km2).max())
    anotar("M4", "pesos de las 6 unidades = A_i / A y suman 1",
           f"suma {cob.peso.sum():.6f}; areas {cob.area_km2.sum():.2f} vs {area_total_km2:.2f} km2; "
           f"max |peso - A_i/A| = {dif_peso:.1e}", abs(cob.peso.sum() - 1) < 1e-5 and dif_peso < 1e-4)

    # La lluvia y la ETp de las unidades, ponderadas por area, dan la de la cuenca que usan M1 y M2
    ancho_p = forz_u.pivot(index="fecha", columns="unidad_id", values="p_mm")[cob.unidad_id]
    ancho_e = forz_u.pivot(index="fecha", columns="unidad_id", values="etp_mm")[cob.unidad_id]
    p_pond = ancho_p.to_numpy() @ cob.peso.to_numpy()
    e_pond = ancho_e.to_numpy() @ cob.peso.to_numpy()
    dif_p_anual = (p_pond.mean() - fz.P.reindex(ancho_p.index).mean()) * 365.25
    dif_e_anual = (e_pond.mean() - fz.ETp.reindex(ancho_e.index).mean()) * 365.25
    anotar("M4", "sum_i (A_i/A) P_i y ETp_i contra la P y ETp de cuenca de M1/M2 (media anual)",
           f"P {p_pond.mean() * 365.25:.0f} vs {fz.P.mean() * 365.25:.0f} mm/ano (dif {dif_p_anual:+.0f}); "
           f"ETp dif {dif_e_anual:+.0f} mm/ano", abs(dif_p_anual) < 0.02 * fz.P.mean() * 365.25
           and abs(dif_e_anual) < 0.02 * fz.ETp.mean() * 365.25)

    # R1 para M4: el ciclo por unidad y el semidistribuido no tienen argumento de caudal
    firmas = {fn.__name__: list(inspect.signature(fn).parameters)
              for fn in (m4.correr_unidad_con_paso_m2, m4.correr_semidistribuido)}
    con_q = {n: a for n, a in firmas.items() if any("obs" in x or x in ("Q", "q") for x in a)}
    anotar("M4", "R1: argumentos de caudal en el simulador de M4", f"{len(con_q)} funciones con argumento de caudal",
           not con_q)

    # R2 para M4: re-simular con los parametros guardados y comparar serie y metricas guardadas
    par_v1, _ = m4.leer_parametros_m2(RES / "m2/calibracion_V1.csv")
    par_nash, nash_par = m4.leer_parametros_m2(RES / "m2/calibracion_NASH.csv")
    comp = pd.read_csv(RES / "m4/comparacion_m2_m4a_m4b.csv").set_index("modelo")
    guardadas = pd.read_csv(RES / "m4/series_agregadas_m2_m4a_m4b.csv", parse_dates=["fecha"], index_col="fecha")
    q_obs = f.q_obs_mm()
    lam_tabla = pd.read_csv(RES / "m4/parametros_m4b_lambda.csv", dtype={"unidad_id": str}).set_index("unidad_id")
    lam = float(lam_tabla.lambda_opt_V1.iloc[0])
    casos = {"M4a_NASH": ({u: par_nash for u in cob.unidad_id}, nash_par),
             "M4b_V1": ({u: {**par_v1, "FC": float(r.FC_awc200cm_mm), "LP": float(r.LP_m4b)}
                         for u, r in cob.set_index("unidad_id").iterrows()}, None)}
    for nombre, (par_u, npar) in casos.items():
        agg, _, bal = m4.correr_semidistribuido(forz_u, cob, par_u, nash_par=npar)
        dif_serie = float(np.abs(agg.q_total.to_numpy() - guardadas[f"{nombre}_q_total"].to_numpy()).max())
        m_b = metricas_todas(agg.q_total.loc["2011":"2022"], q_obs.reindex(agg.index).loc["2011":"2022"])
        dif_nse = abs(m_b["NSE"] - comp.loc[nombre, "B_NSE"])
        anotar("M4", f"R2: {nombre} re-simulado contra la serie y el NSE de B guardados",
               f"serie max |dif| {dif_serie:.1e} mm/dia (CSV con 5 decimales); NSE B {m_b['NSE']:.4f} vs "
               f"{comp.loc[nombre, 'B_NSE']:.4f}; balance cierra {bal['cierra']}",
               dif_serie < 1e-4 and dif_nse < 1e-3 and bal["cierra"])

    # R3 para M4b: lambda es optimo en A (NSE de A baja a ambos lados) y su NSE de B no se uso al elegirlo
    def nse_a(lam_prueba):
        par_u = {u: {**par_v1, "FC": lam_prueba * float(r.FC_awc200cm_mm), "LP": float(r.LP_m4b)}
                 for u, r in cob.set_index("unidad_id").iterrows()}
        agg, _, _ = m4.correr_semidistribuido(forz_u, cob, par_u)
        return nse(agg.q_total.loc["1999":"2010"].to_numpy(), q_obs.reindex(agg.index).loc["1999":"2010"].to_numpy())
    n_menos, n_opt, n_mas = nse_a(lam - 0.05), nse_a(lam), nse_a(lam + 0.05)
    anotar("M4", "R3: lambda calibrado solo con el bloque A (1999-2010) y es maximo local de NSE_A",
           f"lambda {lam:.4f}: NSE_A {n_menos:.5f} / {n_opt:.5f} / {n_mas:.5f} (lambda -0.05 / opt / +0.05)",
           n_opt >= n_menos and n_opt >= n_mas)

    # R4 y R5 para M4: estados fisicos y balance por unidad desde el CSV guardado (continuidad S(t-1))
    uni = pd.read_csv(RES / "m4/series_unidades_m4a_m4b.csv", parse_dates=["fecha"], dtype={"unidad_id": str})
    negativos = int((uni[["SM", "U", "L", "T", "E", "q_total"]] < -1e-12).to_numpy().sum())
    fc_por = {("M4b_V1", u): float(r.FC_awc200cm_mm) for u, r in cob.set_index("unidad_id").iterrows()}
    fc_por.update({("M4b_NASH", u): v for (_, u), v in fc_por.items()})
    sobre_fc = 0
    max_res = 0.0
    for (modelo, u), g in uni.groupby(["modelo", "unidad_id"]):
        fc = fc_por.get((modelo, u), par_nash["FC"] if "NASH" in modelo else par_v1["FC"])
        sobre_fc += int((g.SM > fc + 1e-9).sum())
        s_fin = (g.SM + g.U + g.L + g["T"]).to_numpy()   # g["T"]: agua en la cascada (g.T seria la transpuesta)
        s_ini = np.r_[np.nan, s_fin[:-1]]
        res = residuo_diario([g.P.to_numpy()], [g.E.to_numpy(), g.q_total.to_numpy()], s_ini, s_fin)[1:]
        max_res = max(max_res, float(np.abs(res).max()))
    anotar("M4", "R4/R5: estados >= 0, SM_i <= FC_i y balance por unidad desde el CSV (24 series)",
           f"{negativos} valores negativos; {sobre_fc} dias con SM > FC; max |residuo| {max_res:.1e} mm/dia",
           negativos == 0 and sobre_fc == 0 and max_res < TOL_CSV_MM * 10)


def auditoria_ip(fz):
    """Intervalo de prediccion de M2 con Nash (codigo 40, H24, D-IP1), auditado por una sesion que no lo programo."""
    c40 = importlib.import_module("40_intervalo_prediccion_m2_nash")
    fechas = fz.index
    en_A = np.asarray((fechas >= "1999-01-01") & (fechas <= "2010-12-31"))
    en_B = np.asarray((fechas >= "2011-01-01") & (fechas <= "2022-12-31"))
    q_obs = fz.q_obs.to_numpy()
    q_opt = simular_nash_cal(fz, leer_calibracion("m2/calibracion_NASH.csv")).q_t.to_numpy()
    modelo = pd.read_csv(RES / "m2/ip_modelo_error.csv", index_col=0)["valor"]

    # IP1: el modelo del error sale SOLO de A. Se recalcula aparte, emparejando dias por fecha (no por posicion),
    # y se comprueba que cambiar todo el q observado de B no mueve ni un decimal el modelo guardado.
    e = pd.Series(np.log(q_obs + 0.1) - np.log(q_opt + 0.1), index=fechas)[en_A]
    ayer = e.shift(1, freq="D").reindex(e.index)                 # error del dia anterior en el calendario
    par = e.notna() & ayer.notna()
    mu = e.mean()
    phi = np.sum((e[par] - mu) * (ayer[par] - mu)) / np.sum((ayer[par] - mu) ** 2)   # minimos cuadrados del AR(1)
    sigma = ((e[par] - mu) - phi * (ayer[par] - mu)).std(ddof=1)
    q_obs_B_cambiado = q_obs.copy()
    q_obs_B_cambiado[en_B] *= 3.0
    diag_cambiado, _ = c40.ajustar_error(q_obs_B_cambiado[en_A], q_opt[en_A])
    dif = max(abs(mu - modelo.mu_log), abs(phi - modelo.phi), abs(sigma - modelo.sigma_eta_log))
    anotar("IP", "modelo del error (AR(1) en ln) ajustado solo con A; B no entra",
           f"mu {mu:.4f}, phi {phi:.4f}, sigma_eta {sigma:.4f} recalculados por fecha; max |dif| con el CSV {dif:.1e}; "
           f"q obs de B x3 -> phi {diag_cambiado['phi']:.4f}", dif < 1e-6 and abs(diag_cambiado["phi"] - phi) < 1e-9)

    # IP2: los aceptables se eligen con NSE en A (no en B); se re-simulan 20 juegos al azar de la muestra guardada
    muestra = pd.read_csv(RES / "m2/ip_muestra_parametros.csv")
    resumen = pd.read_csv(RES / "m2/ip_resumen.csv", index_col=0)["valor"]
    validos = muestra[muestra.k2_menor_k1]
    elegidos = validos.sample(20, random_state=1)
    dif_nse = max(abs(nse(c40.simular_q(fz, dict(fila[c40.NOMBRES]))[en_A], q_obs[en_A]) - fila.NSE_A)
                  for _, fila in elegidos.iterrows())
    criterio = bool(((validos.NSE_A >= resumen.umbral_NSE_A) == validos.aceptable).all())
    sin_B = not any("B" in c for c in muestra.columns)
    anotar("IP", "juegos aceptables = NSE en A >= optimo - 0.06 (H17); B no se mira",
           f"{int(muestra.aceptable.sum())} aceptables de {len(muestra)}; 20 juegos re-simulados, max |dif NSE A| "
           f"{dif_nse:.1e}; criterio coherente {criterio}; sin columnas de B {sin_B}",
           dif_nse < 1e-5 and criterio and sin_B and int(muestra.aceptable.sum()) == int(resumen.aceptables))

    # IP3: la simulacion del AR(1) reproduce lo ajustado (media, phi, desviacion estacionaria), normal y bootstrap
    rng = np.random.default_rng(7)
    sim = c40.series_error(4000, 200, modelo.mu_log, modelo.phi, modelo.sigma_eta_log, rng)
    phi_sim = np.mean([np.corrcoef(s[:-1], s[1:])[0, 1] for s in sim])
    innov = rng.standard_t(5, 4000) * modelo.sigma_eta_log / np.sqrt(5 / 3) + 0.3   # colas pesadas y media no nula
    sim_bs = c40.series_error(4000, 200, modelo.mu_log, modelo.phi, modelo.sigma_eta_log, rng, innov)
    anotar("IP", "series AR(1) del Montecarlo recuperan mu, phi y sigma estacionaria (normal y bootstrap)",
           f"media {sim.mean():.4f} vs {modelo.mu_log:.4f}; phi {phi_sim:.3f} vs {modelo.phi:.3f}; sigma "
           f"{sim.std():.3f} vs {modelo.sigma_e_estacionaria_log:.3f}; bootstrap media {sim_bs.mean():.4f}",
           abs(sim.mean() - modelo.mu_log) < 0.01 and abs(phi_sim - modelo.phi) < 0.01
           and abs(sim.std() / modelo.sigma_e_estacionaria_log - 1) < 0.02 and abs(sim_bs.mean() - modelo.mu_log) < 0.01)

    # IP4: la vuelta del log es la inversa exacta (con el error observado se recupera q observado) y la banda es
    # el percentil 2.5-97.5 (con miembros normales estandar da -1.96 y +1.96)
    con_dato = ~np.isnan(q_obs)
    e_obs = np.log(q_obs + 0.1) - np.log(q_opt + 0.1)
    vuelta = (q_opt + 0.1) * np.exp(e_obs) - 0.1
    inf, _, sup = c40.banda(np.random.default_rng(3).normal(size=(200000, 1)))
    anotar("IP", "transformacion log con offset 0.1 invertible y banda = percentiles 2.5 y 97.5",
           f"max |q reconstruido - q obs| {np.max(np.abs(vuelta - q_obs)[con_dato]):.1e} mm/dia; "
           f"percentiles de N(0,1): {inf[0]:.3f}, {sup[0]:.3f}",
           np.max(np.abs(vuelta - q_obs)[con_dato]) < 1e-9 and abs(inf[0] + 1.96) < 0.02 and abs(sup[0] - 1.96) < 0.02)

    # IP5: cobertura recalculada desde la banda diaria guardada (no en memoria), global, picos y estiaje
    b = pd.read_csv(RES / "m2/ip_banda_B_diaria.csv", parse_dates=["fecha"], index_col="fecha").dropna(subset=["q_obs"])
    dentro = (b.q_obs >= b.ip_inf) & (b.q_obs <= b.ip_sup)
    picos, estiaje = b.q_obs >= b.q_obs.quantile(0.9), b.q_obs <= b.q_obs.quantile(0.1)
    cob = pd.read_csv(RES / "m2/ip_cobertura.csv")
    guardada = cob[(cob.bloque == "B") & (cob.banda == "parametros_mas_error_normal")].set_index("grupo").dentro
    recalc = {"todos": dentro.mean(), "altos_10pct": dentro[picos].mean(), "bajos_10pct": dentro[estiaje].mean()}
    dif_cob = max(abs(recalc[g] - guardada[g]) for g in recalc)
    anotar("IP", "cobertura de B recalculada desde ip_banda_B_diaria.csv",
           f"{len(b)} dias: global {100 * recalc['todos']:.1f} %, picos (10 % mas alto) {100 * recalc['altos_10pct']:.1f} %, "
           f"estiaje (10 % mas bajo) {100 * recalc['bajos_10pct']:.1f} %; max |dif| con ip_cobertura.csv {dif_cob:.1e}",
           dif_cob < 1e-4)

    # IP6: cuanto varia la cobertura de un año a otro (los dias seguidos no son independientes: la cobertura global
    # tiene incertidumbre de muestreo mayor que la de 4067 dias sueltos)
    por_anio = dentro.groupby(dentro.index.year).mean()     # cobertura de cada año de B
    anotar("IP", "cobertura por año en B (informativa: variabilidad de muestreo)",
           f"min {100 * por_anio.min():.1f} % ({por_anio.idxmin()}), max {100 * por_anio.max():.1f} % "
           f"({por_anio.idxmax()}); años bajo 90 %: {int((por_anio < 0.90).sum())} de {len(por_anio)}", True)

    # IP7: la hipotesis H24 tiene commit anterior al primer commit con resultados del intervalo (3B.2)
    def primer_commit(ruta):
        salida = subprocess.run(["git", "log", "--reverse", "--format=%ct", "--", ruta], cwd=f.RAIZ,
                                capture_output=True, text=True).stdout.split()
        return int(salida[0]) if salida else None
    t_h24 = primer_commit("hipotesis/H24_intervalo_prediccion.md")
    t_res = primer_commit("resultados/m2/ip_cobertura.csv")
    anotar("IP", "H24 con commit antes de los resultados del intervalo",
           f"H24 {pd.Timestamp(t_h24, unit='s') if t_h24 else 'sin git'} UTC; resultados "
           f"{pd.Timestamp(t_res, unit='s') if t_res else 'sin git'} UTC",
           t_h24 is not None and t_res is not None and t_h24 < t_res)


# ---------------------------------------------------------------- Modulo B, actividad 3 (Andrea Gomez Mahecha)
def auditoria_modulo_b():
    """Recalcula a mano, desde la tabla de Rosetta guardada, el caso base de la actividad 3 en 24027040 (capa 100-200 cm)
    y lo compara con lo que escribio el script 33 en darcy_paso_a_paso_24027040.md."""
    capas = pd.read_csv(RES / "modulo_b/rosetta_parametros_capas.csv", dtype={"unidad_id": str})
    capa = capas[(capas.unidad_id == "24027040") & (capas.profundidad_cm == "100-200cm")].iloc[0]
    ks_m_dia = capa.Ks_cm_dia / 100.0                               # Ks de Rosetta en m/dia
    sy = capa.theta_s - capa.theta_fc_cm3_cm3                       # rendimiento especifico ~ agua drenable por gravedad
    area_trans_m2, longitud_m, dh_carga_m = 500.0, 200.0, 10.0      # caso base del script 33
    q_m3_dia = ks_m_dia * area_trans_m2 * dh_carga_m / longitud_m   # Darcy: Q = Ks A i
    v_poros_m_dia = (q_m3_dia / area_trans_m2) / sy                 # velocidad real = j / n_e (con n_e ~ Sy)
    dv_m3 = sy * 1e6 * 0.50                                         # Delta V = Sy A Delta h, 1 km2 y 0.5 m
    texto = (RES / "modulo_b/darcy_paso_a_paso_24027040.md").read_text(encoding="utf-8")
    esperado = [f"{q_m3_dia:.2f}", f"{v_poros_m_dia:.5f}", f"{dv_m3:,.0f}", f"{sy:.4f}"]
    faltan = [x for x in esperado if x not in texto]
    anotar("ModB", "actividad 3 (24027040, 100-200 cm): Q, v = j/n_e, Delta V y Sy recalculados a mano estan en el .md",
           f"Sy {sy:.4f}; Q {q_m3_dia:.2f} m3/d; v {v_poros_m_dia:.5f} m/d; Delta V {dv_m3:,.0f} m3; no encontrados: {faltan}",
           not faltan)


def main():
    fz = forzantes()
    decisiones_m1(fz)
    riesgo_1(fz)
    riesgo_2(fz)
    riesgo_3(fz)
    riesgo_4_5(fz)
    riesgo_6()
    riesgo_9(fz)
    auditoria_m4(fz)
    auditoria_ip(fz)
    auditoria_modulo_b()
    SALIDA.mkdir(parents=True, exist_ok=True)
    tabla = pd.DataFrame(filas)
    tabla.to_csv(SALIDA / "auditoria_3B3.csv", index=False)
    print(f"\n{(tabla.cumple == 'si').sum()} de {len(tabla)} pruebas cumplen")


if __name__ == "__main__":
    main()

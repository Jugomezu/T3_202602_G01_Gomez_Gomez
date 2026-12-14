"""Complemento automatizado de la auditoria 3B.3 (cierra los vacios de R3, R4, R5, R6, R7 y R8).

Complementa a codigo/24_auditoria_3B3.py sin modificar ningun resultado oficial. Lo escribio Juan con una revision
externa (13 dic) y lo reviso y corrio una sesion de Claude distinta de la que programo los modelos, que corrigio:
  - R8: git log simplifica la historia en los merges y escondia el commit de rangos de M1 del 6 dic; ahora usa
    --full-history y mira el commit que produjo los valores ACTUALES de cada calibracion (12 corridas, no 3).
  - R4: se agrega la medicion del posible SM > FC por punto flotante en modelo_m2.py:47 (W = W - X).
  - R8: se agrega lambda de M4b (rango que quedo en parametros/ despues de calibrar; hallazgo declarado).
Ejecutar desde la raiz del repositorio:
    python codigo/41_auditoria_complemento_3B3.py

Salidas (resultados/auditoria/):
  - auditoria_3B3_complemento.csv     (pruebas nuevas de R3, R4, R5, R6, R7 y R8)
  - inventario_datos_sha256.csv       (R7: fuente, fecha y SHA-256 verificado de cada archivo de datos/)
  - semillas_y_rangos_consolidado.csv (R8: todas las semillas corridas en M1, M2, Nash y robustez V1)
"""
import ast
import hashlib
import importlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1] if (Path(__file__).resolve().parents[1] / "datos").exists() else Path.cwd()
sys.path.insert(0, str(RAIZ / "codigo"))

import forzantes as f  # noqa: E402
from modelo_m1 import simular_m1  # noqa: E402
from modelo_m2 import PARAMETROS, paso_m2, simular_m2  # noqa: E402

c10 = importlib.import_module("10_calibrar_m1")
c13 = importlib.import_module("13_calibrar_m2")

RES = RAIZ / "resultados"
SALIDA = RES / "auditoria"
SALIDA.mkdir(parents=True, exist_ok=True)
filas = []


def anotar(riesgo, prueba, cifra, cumple):
    filas.append({"riesgo": riesgo, "prueba": prueba, "cifra": cifra, "cumple": "si" if cumple else "NO"})
    print(f"[{riesgo}] {'OK ' if cumple else 'NO '} {prueba}: {cifra}")


def leer_cal(ruta_rel):
    return pd.read_csv(RES / ruta_rel, index_col=0)["valor"].to_dict()


# ---------------------------------------------------------------- R3: mascaras directas de 10_calibrar_m1.py
def r3_mascaras_m1(fz):
    calent = (fz.index >= c10.CALENTAMIENTO[0]) & (fz.index <= c10.CALENTAMIENTO[1])
    en_A = (fz.index >= c10.BLOQUE_A[0]) & (fz.index <= c10.BLOQUE_A[1])
    en_B = (fz.index >= c10.BLOQUE_B[0]) & (fz.index <= c10.BLOQUE_B[1])
    cruce_AB = int((en_A & en_B).sum())
    cruce_cal = int((en_A & calent).sum() + (en_B & calent).sum())
    anotar("R3", "mascaras propias de 10_calibrar_m1.py (CALENTAMIENTO, BLOQUE_A, BLOQUE_B)",
           f"A n B = {cruce_AB}; calentamiento en A o B = {cruce_cal}; dias A={int(en_A.sum())}, B={int(en_B.sum())}",
           cruce_AB == 0 and cruce_cal == 0)


# ---------------------------------------------------------------- R4: barrido AST de recortes en modelos
def r4_barrido_recortes():
    funciones_recorte = {"min", "max", "clip", "maximum", "minimum", "where"}
    hallados = []
    for nombre in ("modelo_m1.py", "modelo_m2.py", "nash.py"):
        ruta = RAIZ / "codigo" / nombre
        tree = ast.parse(ruta.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                fn = node.func.id if isinstance(node.func, ast.Name) else (
                    node.func.attr if isinstance(node.func, ast.Attribute) else "")
                if fn in funciones_recorte:
                    hallados.append(f"{nombre}:{node.lineno}:{fn}")
    hallados.sort()
    esperados = {
        "modelo_m1.py:25:min",    # E = min(W, ETp * min(1.0, W / Sc)) (2 llamadas en la misma linea)
        "modelo_m2.py:40:min",    # validacion min(SM, U, L, P, ETp) < 0 -> ValueError
        "modelo_m2.py:46:max",    # X = max(0.0, W - FC)
        "modelo_m2.py:48:min",    # E = min(W, ETp * min(1.0, W / (LP * FC)))
        "modelo_m2.py:51:min",    # D = min(PERC, U_ast)
    }
    sin_justificar = sorted(set(hallados) - esperados)
    anotar("R4", "barrido AST de min/max/clip/where en modelo_m1.py, modelo_m2.py y nash.py",
           f"hallados={len(hallados)} ({', '.join(sorted(set(hallados)))}); no justificados={len(sin_justificar)}",
           len(sin_justificar) == 0)


def r4_desborde_fc():
    """modelo_m2.py:47 hace W = W - X en vez de W = min(W, FC). En punto flotante, si W > 2 FC, W - (W - FC) puede
    quedar 1 ulp (~1e-13 mm) por encima de FC; si ademas E = 0 ese dia, SM > FC y el dia siguiente paso_m2 lanza
    ValueError: la falla seria ruidosa, no silenciosa. Se mide si alguna corrida guardada llego a llenar el suelo."""
    margenes, dias_X = [], 0
    for exp in ("V1", "V2", "V3", "V4", "KGE", "NASH"):
        d = pd.read_csv(RES / f"m2/m2_{exp}_diaria.csv")
        FC = float(leer_cal(f"m2/calibracion_{exp}.csv")["FC"])
        margenes.append(float((d.SM - FC).max()))            # cuanto le falto al suelo para llenarse (negativo)
        dias_X += int((d.X > 0).sum())
    dias_X_m4 = int((pd.read_csv(RES / "m4/series_unidades_m4a_m4b.csv").X > 0).sum())
    rng = np.random.default_rng(0)
    FC_mm = rng.uniform(30, 800, 200000)
    W_mm = FC_mm * rng.uniform(1, 5, 200000)                # suelo lleno: W entre FC y 5 FC
    exceso_mm = (W_mm - (W_mm - FC_mm)) - FC_mm              # lo que queda por encima de FC tras W = W - X
    anotar("R4", "posible SM > FC por punto flotante en modelo_m2.py:47 (W = W - X)",
           f"max(SM - FC) en V1-V4, KGE, Nash: {', '.join(f'{m:.0f}' for m in margenes)} mm; dias con X > 0: "
           f"{dias_X} en M2 y {dias_X_m4} en M4a/M4b; en aritmetica pura ocurre en {100 * (exceso_mm > 0).mean():.0f} % "
           f"de los casos con suelo lleno, solo con W > 2 FC (min W/FC {np.min((W_mm / FC_mm)[exceso_mm > 0]):.2f}), "
           f"de a lo sumo {exceso_mm.max():.1e} mm", dias_X == 0 and dias_X_m4 == 0 and max(margenes) < 0)


# ---------------------------------------------------------------- R5: continuidad S_ini(t) == S(t-1) en M2 y Nash
def r5_continuidad_m2_nash():
    for exp in ("V1", "V2", "V3", "V4", "KGE", "NASH"):
        cal = leer_cal(f"m2/calibracion_{exp}.csv")
        d = pd.read_csv(RES / f"m2/m2_{exp}_diaria.csv", parse_dates=["fecha"], index_col="fecha")
        s0 = c13.iniciales({p: float(cal[p]) for p in PARAMETROS})
        estados = [("SM", s0["SM0"]), ("U", s0["U0"]), ("L", s0["L0"])]
        if exp == "NASH":
            estados.append(("T", 0.0))
        saltos = {}
        for est, val0 in estados:
            esperado = np.r_[val0, d[est].to_numpy()[:-1]]
            saltos[est] = float(np.abs(d[f"{est}_ini"].to_numpy() - esperado).max())
        peor = max(saltos.values())
        texto = "; ".join(f"{k} {v:.1e}" for k, v in saltos.items())
        anotar("R5", f"M2 {exp}: continuidad S_ini(t) - S(t-1) en CSV guardado",
               f"{texto} mm", peor < 1e-5)


# ---------------------------------------------------------------- R6: reproducir los 5 controles 3A.3 (Lab 4)
def r6_controles_3a3():
    # Los 5 escenarios de auditoria/traza_m1_controles.xlsx (15 dias, P = 50 mm en dia 1, 0 despues)
    P = np.zeros(15)
    P[0] = 50.0
    escenarios = [
        ("base", 0.2, 100.0, 2.0, 0.0),
        ("k_0.4", 0.4, 100.0, 2.0, 0.0),
        ("Sc_20", 0.2, 20.0, 2.0, 0.0),
        ("ETp_6", 0.2, 100.0, 6.0, 0.0),
        ("S0_100", 0.2, 100.0, 2.0, 100.0),
    ]
    max_dif = 0.0
    for nombre, k, Sc, etp, s0 in escenarios:
        sim = simular_m1(P, np.full(15, etp), k=k, Sc=Sc, S0=s0)
        # Reproduccion independiente paso a paso segun ecuacion 3.1
        S = s0
        for t in range(15):
            W = S + P[t]
            E = min(W, etp * min(1.0, W / Sc))
            q = k * (W - E)
            S = W - E - q
            max_dif = max(max_dif, abs(sim.E.iloc[t] - E), abs(sim.q.iloc[t] - q), abs(sim.S.iloc[t] - S))
    anotar("R6", "M1 reproduccion de los 5 escenarios de controles 3A.3 (15 dias c/u)",
           f"max |dif| = {max_dif:.1e} mm", max_dif < 1e-12)


# ---------------------------------------------------------------- R7: inventario SHA-256, faltantes vs T1 y no relleno
def r7_datos_y_faltantes(fz):
    datos = RAIZ / "datos"
    archivos = sorted([p for p in datos.rglob("*") if p.is_file() and not p.name.endswith(".meta.json")])
    inv = []
    for p in archivos:
        rel = str(p.relative_to(RAIZ))
        meta_p = Path(str(p) + ".meta.json")
        if not meta_p.exists():
            inv.append({"archivo": rel, "origen": "FALTA .meta.json", "fecha_copia": "", "sha256_meta": "",
                        "sha256_actual": "", "coincide": "NO"})
            continue
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        h_actual = hashlib.sha256(p.read_bytes()).hexdigest()
        h_meta = meta.get("sha256", "")
        inv.append({
            "archivo": rel,
            "origen": meta.get("origen", ""),
            "fecha_copia": meta.get("fecha_copia", ""),
            "sha256_meta": h_meta,
            "sha256_actual": h_actual,
            "coincide": "si" if h_actual == h_meta else "NO",
        })
    df_inv = pd.DataFrame(inv)
    df_inv.to_csv(SALIDA / "inventario_datos_sha256.csv", index=False)
    ok_hash = int((df_inv.coincide == "si").sum())
    anotar("R7", "SHA-256 y metadatos (.meta.json) de todos los archivos en datos/",
           f"{ok_hash}/{len(df_inv)} archivos verificados (ver inventario_datos_sha256.csv)",
           ok_hash == len(df_inv) and len(df_inv) > 0)

    # Contraste directo de faltantes de caudal contra la Tarea 1 (datos/tarea1/flujo_base_bfi.csv)
    t1 = pd.read_csv(datos / "tarea1/flujo_base_bfi.csv").set_index("periodo")
    dias_cal_t1 = int(t1.at["1998-2022", "dias_calendario"])
    dias_con_q_t1 = int(t1.at["1998-2022", "dias_con_dato"])
    faltantes_t1 = dias_cal_t1 - dias_con_q_t1

    # Serie cruda CAMELS-COL y forzantes T3
    raw = pd.read_csv(datos / "camels_col/Hydromet_data_24027010.txt", sep="\t")
    raw["fecha"] = pd.to_datetime(raw.Fecha, format="%d/%m/%Y")
    raw_98_22 = raw[(raw.fecha >= "1998-01-01") & (raw.fecha <= "2022-12-31")]
    con_q_raw = int(raw_98_22.Caudal.notna().sum())
    faltantes_raw = len(fz) - con_q_raw
    faltantes_t3 = int(fz.q_obs.isna().sum())
    anotar("R7", "contraste de faltantes de Q (1998-2022): Tarea 1 vs CAMELS-COL crudo vs forzantes T3",
           f"T1={faltantes_t1} (8601/{dias_cal_t1}); crudo={faltantes_raw}; forzantes T3={faltantes_t3} NaN",
           faltantes_t1 == faltantes_raw == faltantes_t3)

    # Buscar rellenos prohibidos sobre caudal en codigo/*.py
    rellenos_q = []
    for py in sorted((RAIZ / "codigo").glob("*.py")):
        if py.name == Path(__file__).name:
            continue
        for i, linea in enumerate(py.read_text(encoding="utf-8").splitlines(), 1):
            low = linea.lower()
            if any(op in low for op in ("fillna", "interpolate", "ffill", "bfill")) and any(
                q in low for q in ("q_obs", "caudal")
            ):
                rellenos_q.append(f"{py.name}:{i}")
    anotar("R7", "ausencia de fillna/interpolate/ffill/bfill sobre caudal en codigo/*.py",
           f"{len(rellenos_q)} coincidencias", len(rellenos_q) == 0)


# ---------------------------------------------------------------- R8: commits de rangos y tabla consolidada de semillas
def r8_rangos_y_semillas():
    def git(*args):
        return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=True).stdout

    def commit_que_produjo(ruta_rel):
        """Primer commit (historia completa, con ramas unidas) cuyo contenido es igual al de hoy: el que produjo
        los valores actuales. --full-history evita que git esconda commits de ramas que luego se unieron."""
        actual = git("rev-parse", f"HEAD:{ruta_rel}").strip()
        for linea in git("log", "--full-history", "--reverse", "--format=%H %ct", "--", ruta_rel).splitlines():
            h, t = linea.split()
            if subprocess.run(["git", "rev-parse", f"{h}:{ruta_rel}"], cwd=RAIZ, capture_output=True,
                              text=True).stdout.strip() == actual:
                return h, int(t)
        return None, None

    def rango_en_vigor(ruta_rango, t_cal):
        """Ultimo commit de los rangos ANTES de la calibracion (o ninguno)."""
        h = git("log", "--full-history", "-1", "--format=%H %ct", f"--before={t_cal - 1}", "--", ruta_rango).split()
        return (h[0], int(h[1])) if h else (None, None)

    corridas = [("parametros/rangos_M1.csv", "resultados/m1/calibracion_v1.csv")]
    corridas += [("parametros/rangos_M2.csv", f"resultados/m2/calibracion_{e}.csv")
                 for e in ("V1", "V2", "V3", "V4", "KGE", "NASH")]
    corridas += [(f"parametros/rangos_M{m}.csv", f"resultados/auditoria/semillas_v1_m{m}_{s}.csv")
                 for m in (1, 2) for s in (20261211, 20261212)]
    orden = {}
    detalles, malas = [], []
    for f_rango, f_cal in corridas:
        h_cal, t_cal = commit_que_produjo(f_cal)
        h_rng, t_rng = rango_en_vigor(f_rango, t_cal)
        ok = h_rng is not None and t_rng < t_cal
        orden[f_cal] = {"commit_calibracion": h_cal[:7], "fecha_calibracion_utc": pd.Timestamp(t_cal, unit="s"),
                        "commit_rangos_en_vigor": h_rng[:7] if h_rng else "ninguno",
                        "fecha_rangos_utc": pd.Timestamp(t_rng, unit="s") if h_rng else "", "rangos_antes": ok}
        detalles.append(f"{Path(f_cal).stem} {h_cal[:7]} tras rangos {h_rng[:7] if h_rng else 'ninguno'}")
        if not ok:
            malas.append(Path(f_cal).stem)
    anotar("R8", "orden cronologico git (historia completa): rangos con commit anterior a cada calibracion",
           f"{len(corridas) - len(malas)} de {len(corridas)} corridas M1/M2 cumplen ({'; '.join(detalles)})", not malas)

    # lambda de M4b (Andrea Gomez Mahecha): el rango 0.5-6 estaba en el codigo (bounds de minimize_scalar) en el
    # mismo commit de la calibracion; el CSV de parametros/ llego al unir su rama, despues
    h_l, t_l = commit_que_produjo("resultados/m4/parametros_m4b_lambda.csv")
    h_r = git("log", "--full-history", "--reverse", "--format=%H %ct", "--", "parametros/rangos_M4b.csv").split()
    anotar("R8", "M4b: rango de lambda en parametros/ antes de calibrar lambda",
           f"calibracion {h_l[:7]} ({pd.Timestamp(t_l, unit='s')} UTC); rangos_M4b.csv {h_r[0][:7]} "
           f"({pd.Timestamp(int(h_r[1]), unit='s')} UTC); el rango 0.5-6 ya estaba en el codigo del mismo commit",
           int(h_r[1]) < t_l)

    # Consolidar TODAS las semillas corridas en el repo
    semillas = []
    # M1 V1 oficial
    c = leer_cal("m1/calibracion_v1.csv")
    semillas.append({"modelo": "M1", "experimento": "V1", "tipo": "oficial", "semilla": int(float(c["semilla"])),
                     "objetivo": "NSE", "metrica_cal": float(c["A_NSE"]), "metrica_val": float(c["B_NSE"]),
                     "convergio": c["convergio"], "archivo": "resultados/m1/calibracion_v1.csv"})
    # M2 V1-V4, KGE, NASH oficiales
    for exp in ("V1", "V2", "V3", "V4", "KGE", "NASH"):
        c = leer_cal(f"m2/calibracion_{exp}.csv")
        obj = c.get("objetivo", "NSE")
        k_m = "KGE" if obj == "KGE" else "NSE"
        semillas.append({"modelo": "M2+Nash" if exp == "NASH" else "M2", "experimento": exp, "tipo": "oficial",
                         "semilla": int(float(c["semilla"])), "objetivo": obj,
                         "metrica_cal": float(c[f"cal_{k_m}"]), "metrica_val": float(c[f"val_{k_m}"]),
                         "convergio": c["convergio"], "archivo": f"resultados/m2/calibracion_{exp}.csv"})
    # Robustez V1 (semillas adicionales)
    for p in sorted((RES / "auditoria").glob("semillas_v1_*.csv")):
        row = pd.read_csv(p).iloc[0]
        semillas.append({"modelo": row["modelo"], "experimento": "V1", "tipo": "robustez_auditoria",
                         "semilla": int(row["semilla"]), "objetivo": "NSE",
                         "metrica_cal": float(row["NSE_A"]), "metrica_val": float(row["NSE_B"]),
                         "convergio": str(row["convergio"]), "archivo": str(p.relative_to(RAIZ))})
    df_sem = pd.DataFrame(semillas)
    df_sem = df_sem.join(pd.DataFrame([orden.get(a, {}) for a in df_sem.archivo]))   # commits de cada corrida
    df_sem.to_csv(SALIDA / "semillas_y_rangos_consolidado.csv", index=False)
    anotar("R8", "consolidado de todas las semillas corridas (oficiales + robustez V1)",
           f"{len(df_sem)} corridas reportadas en semillas_y_rangos_consolidado.csv", len(df_sem) >= 11)


def main():
    fz = pd.read_csv(RES / "forzantes/forzantes_cuenca_diaria.csv", parse_dates=["fecha"], index_col="fecha")
    r3_mascaras_m1(fz)
    r4_barrido_recortes()
    r4_desborde_fc()
    r5_continuidad_m2_nash()
    r6_controles_3a3()
    r7_datos_y_faltantes(fz)
    r8_rangos_y_semillas()
    tabla = pd.DataFrame(filas)
    tabla.to_csv(SALIDA / "auditoria_3B3_complemento.csv", index=False)
    print(f"\nComplemento: {(tabla.cumple == 'si').sum()} de {len(tabla)} pruebas cumplen")


if __name__ == "__main__":
    main()

"""Calibracion V1 de M1: calibrar en el bloque A y validar en el bloque B (seccion 5 del enunciado).

Periodos (D-M1e): 1998 calentamiento (fuera de las metricas); A = 1999-2010 calibracion; B = 2011-2022 validacion.
Cada simulacion corre 1998-2022 completa desde S0 = 0; las metricas de A y B se calculan solo en su bloque y solo en
dias con caudal observado. El bloque B nunca entra a la funcion objetivo.
Objetivo: maximizar NSE en A (se minimiza 1 - NSE). Rangos: parametros/rangos_M1.csv.

differential_evolution (scipy) en palabras simples: arma una "poblacion" de juegos de parametros al azar dentro de
los rangos; en cada generacion crea juegos nuevos mezclando las diferencias entre otros juegos y se queda con el
nuevo si da mejor NSE. Para cuando la dispersion de la poblacion es pequena (tol) o se acaban las generaciones.

Uso:
  python codigo/10_calibrar_m1.py               corrida real (exige hipotesis/H01_M1_V1.md llena y con commit)
  python codigo/10_calibrar_m1.py --sintetico   prueba: calibra contra un caudal fabricado con parametros conocidos
Salidas (resultados/m1/): calibracion_v1[_sintetico].csv (parametros, metricas A y B, evaluaciones, semilla),
  m1_v1_diaria[_sintetico].csv (S, E, q, q_obs con los parametros calibrados), historial de la evolucion diferencial.
"""
import subprocess
import sys

import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution

import forzantes as f
from balance import residuo_diario, resumen
from metricas import metricas_todas
from modelo_m1 import simular_m1

SEMILLA = 42  # antes 20261205; Juan pidio semilla 42 en todo el repo (D-SEM1)
POBLACION_POR_PARAMETRO = 15     # popsize de scipy: 15 x 2 parametros = 30 juegos por generacion
GENERACIONES_MAX = 300           # presupuesto maximo = 30 x (300 + 1) = 9 030 simulaciones
TOLERANCIA = 1e-8                # criterio de convergencia: desviacion de la poblacion < tol x |media|
CALENTAMIENTO = ("1998-01-01", "1998-12-31")
BLOQUE_A = ("1999-01-01", "2010-12-31")
BLOQUE_B = ("2011-01-01", "2022-12-31")
PARAMETROS_SINTETICOS = {"Sc": 60.0, "k": 0.08}
HIPOTESIS = f.RAIZ / "hipotesis/H01_M1_V1.md"
SALIDA = f.RAIZ / "resultados/m1"


def hipotesis_registrada():
    """La hipotesis debe estar escrita (sin PENDIENTE) y con commit, sin cambios sin guardar (regla 3B.2)."""
    texto = HIPOTESIS.read_text(encoding="utf-8")
    sin_commit = subprocess.run(["git", "status", "--porcelain", str(HIPOTESIS)], cwd=f.RAIZ,
                                capture_output=True, text=True).stdout.strip()
    return "PENDIENTE" not in texto and not sin_commit


def cargar_forzantes(sintetico):
    fz = pd.read_csv(f.RAIZ / "resultados/forzantes/forzantes_cuenca_diaria.csv", parse_dates=["fecha"],
                     index_col="fecha")
    if sintetico:
        # caudal "observado" fabricado con M1 y parametros conocidos, con los mismos huecos que el Q real
        q_fabricado = simular_m1(fz.P, fz.ETp, k=PARAMETROS_SINTETICOS["k"], Sc=PARAMETROS_SINTETICOS["Sc"]).q
        fz["q_obs"] = q_fabricado.where(fz.q_obs.notna())
    return fz


def main(sintetico):
    if not sintetico and not hipotesis_registrada():
        sys.exit(f"Falta la hipotesis: llena {HIPOTESIS.relative_to(f.RAIZ)} y haz commit antes de calibrar (3B.2).")

    fz = cargar_forzantes(sintetico)
    rangos = pd.read_csv(f.RAIZ / "parametros/rangos_M1.csv", index_col="parametro")
    limites = [(rangos.at["Sc", "minimo"], rangos.at["Sc", "maximo"]), (rangos.at["k", "minimo"], rangos.at["k", "maximo"])]
    en_A = (fz.index >= BLOQUE_A[0]) & (fz.index <= BLOQUE_A[1])
    en_B = (fz.index >= BLOQUE_B[0]) & (fz.index <= BLOQUE_B[1])
    q_obs_A = fz.q_obs[en_A].to_numpy()

    evaluaciones = []

    def objetivo(x):
        Sc_mm, k_dia = x
        q_sim = simular_m1(fz.P, fz.ETp, k=k_dia, Sc=Sc_mm).q.to_numpy()
        nse_A = metricas_todas(q_sim[en_A], q_obs_A)["NSE"]
        evaluaciones.append((Sc_mm, k_dia, nse_A))
        return 1 - nse_A

    historial = []

    def anotar_generacion(intermediate_result):   # scipy la llama al final de cada generacion
        historial.append(1 - intermediate_result.fun)

    res = differential_evolution(objetivo, limites, seed=SEMILLA, popsize=POBLACION_POR_PARAMETRO,
                                 maxiter=GENERACIONES_MAX, tol=TOLERANCIA, polish=False,
                                 callback=anotar_generacion)
    Sc_mm, k_dia = res.x

    sim = simular_m1(fz.P, fz.ETp, k=k_dia, Sc=Sc_mm)
    sim["q_obs"] = fz.q_obs
    bal = resumen(residuo_diario([sim.P], [sim.E, sim.q], sim.S_ini, sim.S))
    assert bal["cierra"], bal
    mA = metricas_todas(sim.q[en_A], sim.q_obs[en_A])
    mB = metricas_todas(sim.q[en_B], sim.q_obs[en_B])

    sufijo = "_sintetico" if sintetico else ""
    fila = {"modo": "sintetico" if sintetico else "real", "Sc_mm": Sc_mm, "k_dia": k_dia,
            "tau_dias": -1 / np.log(1 - k_dia), "semilla": SEMILLA, "popsize": POBLACION_POR_PARAMETRO,
            "generaciones_max": GENERACIONES_MAX, "tol": TOLERANCIA, "generaciones": res.nit,
            "simulaciones": res.nfev, "convergio": res.success, "mensaje": res.message,
            **{f"A_{k}": v for k, v in mA.items()}, **{f"B_{k}": v for k, v in mB.items()},
            "E_A_mm_ano": sim.E[en_A].mean() * 365.25, "E_B_mm_ano": sim.E[en_B].mean() * 365.25,
            "residuo_max_abs_mm": bal["max_abs_mm"]}
    if sintetico:
        fila.update({f"{p}_verdadero": v for p, v in PARAMETROS_SINTETICOS.items()})
        # la prueba pasa si la calibracion recupera los parametros con los que se fabrico el caudal
        assert abs(Sc_mm / PARAMETROS_SINTETICOS["Sc"] - 1) < 0.01 and abs(k_dia / PARAMETROS_SINTETICOS["k"] - 1) < 0.01, fila
    SALIDA.mkdir(parents=True, exist_ok=True)
    pd.Series(fila).to_frame("valor").to_csv(SALIDA / f"calibracion_v1{sufijo}.csv")
    sim.round(6).to_csv(SALIDA / f"m1_v1_diaria{sufijo}.csv")
    pd.DataFrame(evaluaciones, columns=["Sc_mm", "k_dia", "NSE_A"]).round(6).to_csv(
        SALIDA / f"evaluaciones_v1{sufijo}.csv", index=False)
    pd.Series(historial, name="mejor_NSE_A").rename_axis("generacion").to_csv(SALIDA / f"historial_de_v1{sufijo}.csv")
    print(pd.Series(fila).to_string())


if __name__ == "__main__":
    main(sintetico="--sintetico" in sys.argv)

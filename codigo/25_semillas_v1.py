"""Robustez a la semilla de la calibracion V1 de M1 y M2 (auditoria 3B.3, riesgo 8; hallazgo H3, aprobado por Juan
2026-12-11). Repite V1 con dos semillas mas y el mismo diseno que la corrida oficial; no reemplaza ningun resultado.

Por que: la evolucion diferencial arranca de una poblacion al azar. Si con otra semilla llega a otro optimo (otros
parametros u otro NSE), el resultado oficial dependeria de la suerte y habria que reportarlo. Se reportan TODAS las
semillas corridas: la oficial (leida de resultados/) y las dos nuevas.

Mismo diseno que 10_calibrar_m1.py y 13_calibrar_m2.py: mismos rangos (parametros/), bloque A 1999-2010 para calibrar,
bloque B 2011-2022 para validar, 1998 calentamiento, mismo popsize, generaciones, tol y polish = False. Lo unico que
cambia es la semilla.

Uso: python codigo/25_semillas_v1.py m1|m2 SEMILLA
Salida: resultados/auditoria/semillas_v1_<modelo>_<semilla>.csv (una fila con parametros y metricas de A y B)
"""
import importlib
import sys

import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution

import forzantes as f
from metricas import metricas_todas, nse
from modelo_m1 import simular_m1
from modelo_m2 import PARAMETROS, simular_m2

c10 = importlib.import_module("10_calibrar_m1")
c13 = importlib.import_module("13_calibrar_m2")
SEMILLAS_NUEVAS = (20261211, 20261212)   # fecha de la auditoria; escogidas antes de correr
SALIDA = f.RAIZ / "resultados/auditoria"


def calibrar(modelo, semilla):
    fz = pd.read_csv(f.RAIZ / "resultados/forzantes/forzantes_cuenca_diaria.csv", parse_dates=["fecha"],
                     index_col="fecha")
    en_A, en_B = c13.mascaras("V1", fz.index, fz.P)
    q_obs_A = fz.q_obs[en_A].to_numpy()
    if modelo == "m1":
        nombres, modulo = ["Sc", "k"], c10
        rangos = pd.read_csv(f.RAIZ / "parametros/rangos_M1.csv", index_col="parametro")

        def simular(x):
            return simular_m1(fz.P, fz.ETp, k=x[1], Sc=x[0]).q.to_numpy()
    else:
        nombres, modulo = list(PARAMETROS), c13
        rangos = pd.read_csv(f.RAIZ / "parametros/rangos_M2.csv", index_col="parametro")

        def simular(x):
            par = dict(zip(PARAMETROS, x))
            return simular_m2(fz.P, fz.ETp, par, **c13.iniciales(par)).q.to_numpy()
    limites = [(rangos.at[p, "minimo"], rangos.at[p, "maximo"]) for p in nombres]

    def objetivo(x):
        if modelo == "m2" and x[5] >= x[4]:     # k2 >= k1: se descarta igual que en 13_calibrar_m2.py
            return 10.0
        return 1 - nse(simular(x)[en_A], q_obs_A)

    res = differential_evolution(objetivo, limites, seed=semilla, popsize=modulo.POBLACION_POR_PARAMETRO,
                                 maxiter=modulo.GENERACIONES_MAX, tol=modulo.TOLERANCIA, polish=False)
    q_sim = simular(res.x)
    mA = metricas_todas(q_sim[en_A], fz.q_obs.to_numpy()[en_A])
    mB = metricas_todas(q_sim[en_B], fz.q_obs.to_numpy()[en_B])
    fila = {"modelo": modelo.upper(), "semilla": semilla, **dict(zip(nombres, res.x)), "generaciones": res.nit,
            "simulaciones": res.nfev, "convergio": res.success, "NSE_A": mA["NSE"], "NSE_B": mB["NSE"],
            "KGE_A": mA["KGE"], "KGE_B": mB["KGE"], "PBIAS_B_pct": mB["PBIAS_pct"]}
    SALIDA.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([fila]).to_csv(SALIDA / f"semillas_v1_{modelo}_{semilla}.csv", index=False)
    print(pd.Series(fila).to_string())


if __name__ == "__main__":
    calibrar(sys.argv[1], int(sys.argv[2]))

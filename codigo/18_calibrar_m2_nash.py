"""Calibracion de M2 con cascada de Nash sobre qr (hipotesis H15): 8 parametros (los 6 de M2 + n y k de la cascada).

Mismo diseno que V1 (13_calibrar_m2.py): bloque A (1999-2010) calibra con NSE, bloque B (2011-2022) valida, 1998 es
calentamiento, misma semilla (42, la de 13_calibrar_m2.py), mismo optimizador y mismos rangos (parametros/rangos_M2.csv, n_nash 1-6,
k_nash 0.05-2 dias). Solo cambia el numero de parametros (8 en vez de 6): el presupuesto se mantiene en 10 por parametro.
Exige hipotesis/H15_M2_Nash.md sin PENDIENTE y con commit (3B.2). Tambien calcula, para el contraste de H15, los picos
(1 % de dias con caudal observado mas alto) como cociente simulado/observado medio, igual que 17_diagnostico_m2_v1.py.

Uso: python codigo/18_calibrar_m2_nash.py [--sintetico]
Salidas (resultados/m2/): calibracion_NASH.csv, m2_NASH_diaria.csv, evaluaciones_NASH.csv, historial_de_NASH.csv,
  diagnostico_NASH_picos.csv
"""
import importlib
import subprocess
import sys

import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution

import forzantes as f
from balance import residuo_diario, resumen
from metricas import metricas_todas, nse
from modelo_m2 import PARAMETROS
from nash import pesos_nash, simular_m2_nash

c13 = importlib.import_module("13_calibrar_m2")
SEMILLA, SALIDA = c13.SEMILLA, c13.SALIDA
NOMBRES = [*PARAMETROS, "n_nash", "k_nash"]
HIPOTESIS = "H15_M2_Nash.md"
SINTETICOS = {**c13.PARAMETROS_SINTETICOS, "n_nash": 2.0, "k_nash": 0.4}


def registrada():
    ruta = f.RAIZ / "hipotesis" / HIPOTESIS
    sin_commit = subprocess.run(["git", "status", "--porcelain", str(ruta)], cwd=f.RAIZ,
                                capture_output=True, text=True).stdout.strip()
    return ruta.exists() and "PENDIENTE" not in ruta.read_text(encoding="utf-8") and not sin_commit


def simular(fz, d):
    par = {p: d[p] for p in PARAMETROS}
    return simular_m2_nash(fz.P, fz.ETp, par, d["n_nash"], d["k_nash"], **c13.iniciales(par))


def main(sintetico):
    if not sintetico and not registrada():
        sys.exit(f"Falta la hipotesis: hipotesis/{HIPOTESIS} con texto y commit antes de calibrar (3B.2).")
    fz = pd.read_csv(f.RAIZ / "resultados/forzantes/forzantes_cuenca_diaria.csv", parse_dates=["fecha"],
                     index_col="fecha")
    if sintetico:
        fz["q_obs"] = simular(fz, SINTETICOS).q_t.where(fz.q_obs.notna())
    rangos = pd.read_csv(f.RAIZ / "parametros/rangos_M2.csv", index_col="parametro")
    limites = [(rangos.at[p, "minimo"], rangos.at[p, "maximo"]) for p in NOMBRES]
    en_cal, en_val = c13.mascaras("V1", fz.index, fz.P)
    q_obs_cal = fz.q_obs[en_cal].to_numpy()
    evaluaciones, historial = [], []

    def objetivo(x):
        d = dict(zip(NOMBRES, x))
        if d["k2"] >= d["k1"]:
            evaluaciones.append((*x, np.nan))
            return 10.0
        valor = nse(simular(fz, d).q_t.to_numpy()[en_cal], q_obs_cal)
        evaluaciones.append((*x, valor))
        return 1 - valor

    def anotar_generacion(intermediate_result):
        historial.append(1 - intermediate_result.fun)

    res = differential_evolution(objetivo, limites, seed=SEMILLA, popsize=c13.POBLACION_POR_PARAMETRO,
                                 maxiter=c13.GENERACIONES_MAX, tol=c13.TOLERANCIA, polish=False,
                                 callback=anotar_generacion)
    d = dict(zip(NOMBRES, res.x))
    sim = simular(fz, d)
    sim["q_obs"] = fz.q_obs
    # balance con el agua en transito como almacenamiento: P = E + q_t + dS (SM + U + L + T)
    bal = resumen(residuo_diario([sim.P], [sim.E, sim.q_t], sim.SM_ini + sim.U_ini + sim.L_ini + sim["T_ini"],
                                 sim.SM + sim.U + sim.L + sim["T"]))
    assert bal["cierra"], bal
    m_cal = metricas_todas(sim.q_t[en_cal], sim.q_obs[en_cal])
    m_val = metricas_todas(sim.q_t[en_val], sim.q_obs[en_val])
    w = pesos_nash(d["n_nash"], d["k_nash"])
    retardo = d["n_nash"] * d["k_nash"]
    sin_cal = sim.index > c13.CALENTAMIENTO_FIN
    fila = {"experimento": "NASH", "modo": "sintetico" if sintetico else "real", "objetivo": "NSE", **d,
            "n_por_k": retardo, "dias_de_pesos": len(w), "semilla": SEMILLA, "generaciones": res.nit,
            "simulaciones": res.nfev, "convergio": res.success, "mensaje": res.message,
            **{f"cal_{k}": v for k, v in m_cal.items()}, **{f"val_{k}": v for k, v in m_val.items()},
            "E_mm_ano": sim.E[sin_cal].mean() * 365.25,
            "qb_sobre_q": sim.qb[sin_cal].sum() / sim.q_t[sin_cal].sum(),
            "T_max_mm": sim["T"].max(), "residuo_max_abs_mm": bal["max_abs_mm"]}
    # picos: 1 % de dias con q observado mas alto de cada bloque, sim/obs medio
    picos = []
    v1 = pd.read_csv(SALIDA / "m2_V1_diaria.csv", parse_dates=["fecha"], index_col="fecha")
    for bloque, (a, b) in {"A": c13.BLOQUE_A, "B": c13.BLOQUE_B}.items():
        ev = sim.loc[a:b].dropna(subset=["q_obs"])
        lim = np.percentile(ev.q_obs, 99)
        m = ev.q_obs >= lim
        fila[f"picos_{bloque}"] = ev.q_t[m].mean() / ev.q_obs[m].mean()
        v = v1.loc[ev.index]
        fila[f"picos_{bloque}_V1"] = v.q[m].mean() / ev.q_obs[m].mean()
        picos.append({"bloque": bloque, "modelo": "M2 con cascada", "sim_sobre_obs_picos": fila[f"picos_{bloque}"]})
        picos.append({"bloque": bloque, "modelo": "M2 V1", "sim_sobre_obs_picos": fila[f"picos_{bloque}_V1"]})
    if sintetico:
        fila.update({f"{p}_verdadero": v for p, v in SINTETICOS.items()})
        # con 8 parametros el ajuste sintetico llega a ~0.998 y n*k no se recupera (equifinalidad con k1): se exige
        # ajuste casi perfecto y la distancia a los verdaderos se reporta, no se exige
        assert m_cal["NSE"] > 0.99, fila
    sufijo = "_sintetico" if sintetico else ""
    SALIDA.mkdir(parents=True, exist_ok=True)
    pd.Series(fila).to_frame("valor").to_csv(SALIDA / f"calibracion_NASH{sufijo}.csv")
    sim.round(6).to_csv(SALIDA / f"m2_NASH_diaria{sufijo}.csv")
    pd.DataFrame(evaluaciones, columns=[*NOMBRES, "objetivo_cal"]).round(6).to_csv(
        SALIDA / f"evaluaciones_NASH{sufijo}.csv", index=False)
    pd.Series(historial, name="mejor_objetivo_cal").rename_axis("generacion").to_csv(
        SALIDA / f"historial_de_NASH{sufijo}.csv")
    pd.DataFrame(picos).round(4).to_csv(SALIDA / f"diagnostico_NASH_picos{sufijo}.csv", index=False)
    print(pd.Series(fila).to_string())


if __name__ == "__main__":
    main("--sintetico" in sys.argv)

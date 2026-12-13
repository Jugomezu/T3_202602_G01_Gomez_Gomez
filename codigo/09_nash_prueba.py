"""Cascada de Nash sobre el flujo rapido de M2: pesos y una corrida de PRUEBA (sin calibrar, n y k ilustrativos).

n y k definitivos dependen de D13 (de crecidas observadas o calibrando solo n y k en A con HBV fijo).
Aqui: pesos de varias combinaciones y M2 (parametros de 08) con y sin Nash para n = 2, k = 1 dia, con el balance
incluido el almacenamiento en transito.
Salidas (resultados/m2/): nash_pesos_ejemplo.csv, m2_nash_prueba_diaria.csv, m2_nash_prueba_resumen.csv
Uso: python codigo/09_nash_prueba.py
"""
import numpy as np
import pandas as pd

import forzantes as f
from balance import residuo_diario, resumen
from nash import TOL_COLA, pesos_nash, simular_m2_nash

PAR = {"FC": 200.0, "beta": 2.0, "LP": 0.7, "PERC": 2.0, "k1": 0.2, "k2": 0.02}
INI = {"SM0": PAR["FC"] / 2, "U0": 0.0, "L0": 0.0}
N, K = 2.0, 1.0
EJEMPLOS = [(1, 0.5), (1, 1), (2, 0.5), (2, 1), (3, 1), (4, 0.5)]
CALENTAMIENTO_FIN = "1998-12-31"
SALIDA = f.RAIZ / "resultados/m2"
SALIDA.mkdir(parents=True, exist_ok=True)

pesos = pd.DataFrame({f"n{n}_k{k}": pd.Series(pesos_nash(n, k)) for n, k in EJEMPLOS}).fillna(0.0)
pesos.index.name = "dia"
pesos.round(8).to_csv(SALIDA / "nash_pesos_ejemplo.csv")

fz = pd.read_csv(f.RAIZ / "resultados/forzantes/forzantes_cuenca_diaria.csv", parse_dates=["fecha"], index_col="fecha")
sim = simular_m2_nash(fz.P, fz.ETp, PAR, n=N, k=K, **INI)
sim["q_obs"] = fz.q_obs
sim["res_cascada"] = residuo_diario([sim.qr], [sim.qr_t], sim.T_ini, sim["T"])
sim["res_total"] = residuo_diario([sim.P], [sim.E, sim.q_t], sim.SM_ini + sim.U_ini + sim.L_ini + sim.T_ini,
                                  sim.SM + sim.U + sim.L + sim["T"])
bal = {k: resumen(sim[k]) for k in ("res_cascada", "res_total")}
for k, b in bal.items():
    assert b["cierra"], (k, b)
sim[["P", "ETp", "qr", "qb", "q", "qr_t", "T", "q_t", "q_obs", "res_cascada", "res_total"]].round(6).to_csv(
    SALIDA / "m2_nash_prueba_diaria.csv")

ev = sim.loc[sim.index > CALENTAMIENTO_FIN].dropna(subset=["q_obs"])
nse = lambda s: 1 - ((s - ev.q_obs) ** 2).sum() / ((ev.q_obs - ev.q_obs.mean()) ** 2).sum()
w = pesos_nash(N, K)
fila = {"n": N, "k_dias": K, "tol_cola": TOL_COLA, "dias_de_pesos": len(w),
        "retardo_medio_dias": float((np.arange(len(w)) * w).sum() + 0.5),
        "NSE_sin_nash_indicativo": nse(ev.q), "NSE_con_nash_indicativo": nse(ev.q_t),
        "q_max_sin_nash": ev.q.max(), "q_max_con_nash": ev.q_t.max(), "q_obs_max": ev.q_obs.max(),
        "T_medio_mm": sim["T"].mean(), "T_max_mm": sim["T"].max()}
for k, b in bal.items():
    fila[f"{k}_acum_mm"] = b["acumulado_mm"]
    fila[f"{k}_max_abs_mm"] = b["max_abs_mm"]
pd.Series(fila).to_frame("valor").to_csv(SALIDA / "m2_nash_prueba_resumen.csv")
print(pd.Series(fila).to_string())

"""Primera corrida de M1 con forzantes reales (1998-2022), parametros de PRUEBA (sin calibrar).

Objetivo: ver que M1 corre de punta a punta con P = (IMERG + PL)/2 y ETp FAO-56, y que el balance de masa cierra
calculado aparte con las series guardadas. No es un experimento: no se interpreta el ajuste.
Parametros: Sc = 200 mm, k = 0.05 /dia (tau = -1/ln(1-k) = 19.5 dias), S0 = 0; 1998 es calentamiento.
Salidas (resultados/m1/): m1_prueba_diaria.csv (S_ini, P, ETp, E, q, S, q_obs, residuo), m1_prueba_resumen.csv
Uso: python codigo/07_corrida_m1_prueba.py
"""
import numpy as np
import pandas as pd

import forzantes as f
from balance import residuo_diario, resumen
from modelo_m1 import simular_m1

SC, K, S0 = 200.0, 0.05, 0.0
CALENTAMIENTO_FIN = "1998-12-31"
SALIDA = f.RAIZ / "resultados/m1"
SALIDA.mkdir(parents=True, exist_ok=True)

fz = pd.read_csv(f.RAIZ / "resultados/forzantes/forzantes_cuenca_diaria.csv", parse_dates=["fecha"], index_col="fecha")
sim = simular_m1(fz.P, fz.ETp, k=K, Sc=SC, S0=S0)       # el simulador solo ve P y ETp
sim["q_obs"] = fz.q_obs
sim["residuo"] = residuo_diario([sim.P], [sim.E, sim.q], sim.S_ini, sim.S)
bal = resumen(sim.residuo)
assert bal["cierra"], bal
sim.round(6).to_csv(SALIDA / "m1_prueba_diaria.csv")

ev = sim.loc[sim.index > CALENTAMIENTO_FIN]
con_q = ev.dropna(subset=["q_obs"])
anual = lambda s: s.mean() * 365.25
nse = 1 - ((con_q.q - con_q.q_obs) ** 2).sum() / ((con_q.q_obs - con_q.q_obs.mean()) ** 2).sum()
fila = {"Sc_mm": SC, "k_dia": K, "tau_dias": round(-1 / np.log(1 - K), 1), "S0_mm": S0,
        "P_mm_ano": anual(ev.P), "ETp_mm_ano": anual(ev.ETp), "E_mm_ano": anual(ev.E), "q_sim_mm_ano": anual(ev.q),
        "q_obs_mm_ano_dias_con_q": anual(con_q.q_obs), "q_sim_mm_ano_dias_con_q": anual(con_q.q),
        "E_sobre_ETp": ev.E.sum() / ev.ETp.sum(), "S_medio_mm": ev.S.mean(), "S_max_mm": ev.S.max(),
        "dS_periodo_mm": ev.S.iloc[-1] - ev.S_ini.iloc[0], "NSE_indicativo": nse,
        "residuo_acumulado_mm": bal["acumulado_mm"], "residuo_max_abs_mm": bal["max_abs_mm"], "tolerancia_mm": bal["tolerancia_mm"]}
pd.Series(fila).round(4).to_frame("valor").to_csv(SALIDA / "m1_prueba_resumen.csv")
print(pd.Series(fila).round(3).to_string())

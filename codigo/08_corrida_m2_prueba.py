"""Primera corrida de M2 con forzantes reales (1998-2022), parametros de PRUEBA (sin calibrar).

Objetivo: ver que M2 corre de punta a punta con P = (IMERG + PL)/2 y ETp FAO-56, y que el balance de masa de cada
tanque cierra, calculado aparte con las series guardadas. No es un experimento: no se interpreta el ajuste.
Parametros: los de la traza (FC 200, beta 2, LP 0.7, PERC 2, k1 0.2, k2 0.02); SM0 = FC/2, U0 = L0 = 0;
1998 es calentamiento.
Ademas revisa el calentamiento: corre 1998-1999 con el modelo vacio y con el modelo lleno (SM = FC, U = 50, L = 300)
y guarda cuanto difiere q entre los dos.
Salidas (resultados/m2/): m2_prueba_diaria.csv (estados, flujos, q_obs y residuos), m2_prueba_resumen.csv,
m2_prueba_calentamiento.csv
Uso: python codigo/08_corrida_m2_prueba.py
"""
import numpy as np
import pandas as pd

import forzantes as f
from balance import residuo_diario, resumen
from modelo_m2 import simular_m2

PAR = {"FC": 200.0, "beta": 2.0, "LP": 0.7, "PERC": 2.0, "k1": 0.2, "k2": 0.02}
INI = {"SM0": PAR["FC"] / 2, "U0": 0.0, "L0": 0.0}
CALENTAMIENTO_FIN = "1998-12-31"
SALIDA = f.RAIZ / "resultados/m2"
SALIDA.mkdir(parents=True, exist_ok=True)

fz = pd.read_csv(f.RAIZ / "resultados/forzantes/forzantes_cuenca_diaria.csv", parse_dates=["fecha"], index_col="fecha")
sim = simular_m2(fz.P, fz.ETp, PAR, **INI)              # el simulador solo ve P y ETp
sim["q_obs"] = fz.q_obs

# Balance por tanque, independiente de paso_m2 (3.6)
res = {
    "res_suelo": residuo_diario([sim.P], [sim.R, sim.X, sim.E], sim.SM_ini, sim.SM),
    "res_rapido": residuo_diario([sim.R, sim.X], [sim.D, sim.qr], sim.U_ini, sim.U),
    "res_lento": residuo_diario([sim.D], [sim.qb], sim.L_ini, sim.L),
    "res_total": residuo_diario([sim.P], [sim.E, sim.q], sim.SM_ini + sim.U_ini + sim.L_ini, sim.SM + sim.U + sim.L),
}
bal = {}
for k, r in res.items():
    sim[k] = r
    bal[k] = resumen(r)
    assert bal[k]["cierra"], (k, bal[k])
sim.round(6).to_csv(SALIDA / "m2_prueba_diaria.csv")

ev = sim.loc[sim.index > CALENTAMIENTO_FIN]
con_q = ev.dropna(subset=["q_obs"])
anual = lambda s: s.mean() * 365.25
nse = 1 - ((con_q.q - con_q.q_obs) ** 2).sum() / ((con_q.q_obs - con_q.q_obs.mean()) ** 2).sum()
S_tot = ev.SM + ev.U + ev.L
S_ini_tot = ev.SM_ini.iloc[0] + ev.U_ini.iloc[0] + ev.L_ini.iloc[0]
fila = {**PAR, **INI,
        "P_mm_ano": anual(ev.P), "ETp_mm_ano": anual(ev.ETp), "E_mm_ano": anual(ev.E), "q_sim_mm_ano": anual(ev.q),
        "qr_mm_ano": anual(ev.qr), "qb_mm_ano": anual(ev.qb), "X_mm_ano": anual(ev.X), "D_mm_ano": anual(ev.D),
        "fraccion_base_qb_sobre_q": ev.qb.sum() / ev.q.sum(),
        "q_obs_mm_ano_dias_con_q": anual(con_q.q_obs), "q_sim_mm_ano_dias_con_q": anual(con_q.q),
        "E_sobre_ETp": ev.E.sum() / ev.ETp.sum(), "dias_D_igual_PERC": int((ev.D == PAR["PERC"]).sum()),
        "SM_medio_mm": ev.SM.mean(), "U_medio_mm": ev.U.mean(), "L_medio_mm": ev.L.mean(),
        "dS_periodo_mm": S_tot.iloc[-1] - S_ini_tot, "NSE_indicativo": nse}
for k, b in bal.items():
    fila[f"{k}_acum_mm"] = b["acumulado_mm"]
    fila[f"{k}_max_abs_mm"] = b["max_abs_mm"]
fila["tolerancia_mm"] = bal["res_total"]["tolerancia_mm"]
# Calentamiento: estados iniciales contrastantes
vacio = simular_m2(fz.P[:730], fz.ETp[:730], PAR, SM0=0.0, U0=0.0, L0=0.0)
lleno = simular_m2(fz.P[:730], fz.ETp[:730], PAR, SM0=PAR["FC"], U0=50.0, L0=300.0)
cal = pd.DataFrame({"q_vacio": vacio.q, "q_lleno": lleno.q, "dif_abs_mm": (lleno.q - vacio.q).abs(),
                    "dif_rel_pct": 100 * (lleno.q - vacio.q).abs() / vacio.q.where(vacio.q > 0)})
cal.round(6).to_csv(SALIDA / "m2_prueba_calentamiento.csv")
fila["dif_q_vacio_lleno_dia365_mm"] = cal.dif_abs_mm.iloc[364]
fila["dif_q_vacio_lleno_dia365_pct"] = cal.dif_rel_pct.iloc[364]
pd.Series(fila).to_frame("valor").to_csv(SALIDA / "m2_prueba_resumen.csv")
print(pd.Series(fila).to_string())

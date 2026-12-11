"""Sensibilidad de M2 (enunciado 6.2, hipotesis H16) y comparacion con M1 en P y ETp.

Base: M2 de V1 calibrado (resultados/m2/calibracion_V1.csv) y M1 de V1 (resultados/m1/calibracion_v1.csv), SIN recalibrar.
Perturbaciones permanentes (cada una por separado; se repite el calentamiento: la simulacion corre 1998-2022 completa
desde los mismos estados iniciales SM0 = FC/2, U0 = L0 = 0 y las estadisticas usan 1999-2022):
  P y ETp  x0.8, x0.9, x1.1, x1.2 (M2 y M1)          FC  x0.5, x0.75, x1.25, x1.5
  PERC, k1, k2  x0.5 y x1.5 (k2 < k1 se verifica; si una combinacion lo viola se salta y se avisa)
Estadisticas de q simulado: media y caudales de excedencia como en H16: Q5 = caudal alto (excedido 5 % del tiempo = percentil 95 de q diario),
Q95 = caudal bajo (excedido 95 % = percentil 5);
ET real media; almacenamientos medios SM, U, L (M2) o S (M1); elasticidad (dq/q)/(dX/X) respecto a la perturbacion.
Evento controlado: la ventana de 30 dias que empieza 5 dias antes del mayor total de P en 5 dias (1999-2022); estados U y
L de la corrida base al inicio de la ventana; SM inicial = 10, 50 y 90 % de FC; sin nuevo calentamiento.
Cada corrida revisa el balance diario (balance.py).
Uso: python codigo/19_sensibilidad_m2.py        Salidas (resultados/m2/): sensibilidad_m2.csv, sensibilidad_m1.csv,
  sensibilidad_evento_m2.csv
"""
import numpy as np
import pandas as pd

import forzantes as f
from balance import residuo_diario, resumen
from modelo_m1 import simular_m1
from modelo_m2 import simular_m2

FZ = pd.read_csv(f.RAIZ / "resultados/forzantes/forzantes_cuenca_diaria.csv", parse_dates=["fecha"], index_col="fecha")
P0, E0 = FZ.P, FZ.ETp
b2 = pd.read_csv(f.RAIZ / "resultados/m2/calibracion_V1.csv", index_col=0)["valor"]
BASE2 = {p: float(b2[p]) for p in ("FC", "beta", "LP", "PERC", "k1", "k2")}
b1 = pd.read_csv(f.RAIZ / "resultados/m1/calibracion_v1.csv", index_col=0)["valor"]
BASE1 = {"Sc": float(b1["Sc_mm"]), "k": float(b1["k_dia"])}
SALIDA = f.RAIZ / "resultados"
CAL = "1998-12-31"


def correr2(P, ETp, par):
    s = simular_m2(P, ETp, par, SM0=par["FC"] / 2, U0=0.0, L0=0.0)
    r = resumen(residuo_diario([s.P], [s.E, s.q], s.SM_ini + s.U_ini + s.L_ini, s.SM + s.U + s.L))
    assert r["cierra"], r
    return s


def estad2(s):
    s = s[s.index > CAL]
    return {"q_medio": s.q.mean(), "Q95_excedencia_bajo": s.q.quantile(0.05), "Q5_excedencia_alto": s.q.quantile(0.95), "ET_real": s.E.mean(),
            "SM_medio": s.SM.mean(), "U_medio": s.U.mean(), "L_medio": s.L.mean(), "qb_sobre_q": s.qb.sum() / s.q.sum()}


def correr1(P, ETp, p):
    s = simular_m1(P, ETp, k=p["k"], Sc=p["Sc"], S0=0.0)
    r = resumen(residuo_diario([s.P], [s.E, s.q], s.S_ini, s.S))
    assert r["cierra"], r
    return s


def estad1(s):
    s = s[s.index > CAL]
    return {"q_medio": s.q.mean(), "Q95_excedencia_bajo": s.q.quantile(0.05), "Q5_excedencia_alto": s.q.quantile(0.95), "ET_real": s.E.mean(),
            "S_medio": s.S.mean()}


def tabla(base, filas, claves):
    out = pd.DataFrame(filas)
    for c in claves:
        out[f"d_{c}_pct"] = 100 * (out[c] / base[c] - 1)
    return out


def main():
    # ---- M2
    base = estad2(correr2(P0, E0, BASE2))
    filas = [{"perturbacion": "base", "factor": 1.0, **base}]
    claves = list(base)
    for nombre in ("P", "ETp", "FC", "PERC", "k1", "k2"):
        fac = (0.8, 0.9, 1.1, 1.2) if nombre in ("P", "ETp") else (0.5, 0.75, 1.25, 1.5) if nombre == "FC" else (0.5, 1.5)
        for x in fac:
            par = dict(BASE2)
            P, E = P0, E0
            if nombre == "P":
                P = P0 * x
            elif nombre == "ETp":
                E = E0 * x
            else:
                par[nombre] = par[nombre] * x
            if par["k2"] >= par["k1"]:
                print(f"salta {nombre} x{x}: k2 >= k1"); continue
            filas.append({"perturbacion": nombre, "factor": x, **estad2(correr2(P, E, par))})
    t = tabla(base, filas, claves)
    t["elasticidad_q"] = (t.d_q_medio_pct / 100) / (t.factor - 1)
    t.round(5).to_csv(SALIDA / "m2/sensibilidad_m2.csv", index=False)
    # ---- M1
    base1 = estad1(correr1(P0, E0, BASE1))
    filas1 = [{"perturbacion": "base", "factor": 1.0, **base1}]
    for nombre in ("P", "ETp"):
        for x in (0.8, 0.9, 1.1, 1.2):
            filas1.append({"perturbacion": nombre, "factor": x,
                           **estad1(correr1(P0 * x if nombre == "P" else P0, E0 * x if nombre == "ETp" else E0, BASE1))})
    t1 = tabla(base1, filas1, list(base1))
    t1["elasticidad_q"] = (t1.d_q_medio_pct / 100) / (t1.factor - 1)
    t1.round(5).to_csv(SALIDA / "m1/sensibilidad_m1.csv", index=False)
    # ---- evento controlado
    sb = correr2(P0, E0, BASE2)
    p5 = P0[P0.index > CAL].rolling(5).sum()
    fin = p5.idxmax()
    ini = fin - pd.Timedelta(days=9)           # 5 dias antes del evento + 5 dias del evento
    ventana = sb.loc[ini: ini + pd.Timedelta(days=29)]
    U0, L0 = float(ventana.U_ini.iloc[0]), float(ventana.L_ini.iloc[0])
    ev = []
    for frac in (0.1, 0.5, 0.9):
        par = dict(BASE2)
        s = simular_m2(P0.loc[ventana.index], E0.loc[ventana.index], par, SM0=frac * par["FC"], U0=U0, L0=L0)
        r = resumen(residuo_diario([s.P], [s.E, s.q], s.SM_ini + s.U_ini + s.L_ini, s.SM + s.U + s.L))
        assert r["cierra"], r
        ev.append({"SM0_frac_FC": frac, "SM0_mm": frac * par["FC"], "inicio": ini.date(), "P_ventana_mm": s.P.sum(),
                   "q_pico_mm_dia": s.q.max(), "dia_pico": int(np.argmax(s.q.values)), "q_total_mm": s.q.sum(),
                   "qr_total_mm": s.qr.sum(), "R_total_mm": s.R.sum(), "X_total_mm": s.X.sum(), "ET_total_mm": s.E.sum()})
    pd.DataFrame(ev).round(4).to_csv(SALIDA / "m2/sensibilidad_evento_m2.csv", index=False)
    pd.set_option("display.width", 250)
    print(t[["perturbacion", "factor", "q_medio", "Q95_excedencia_bajo", "Q5_excedencia_alto", "ET_real", "SM_medio", "U_medio", "L_medio", "elasticidad_q"]].round(3))
    print(t1[["perturbacion", "factor", "q_medio", "Q95_excedencia_bajo", "Q5_excedencia_alto", "ET_real", "S_medio", "elasticidad_q"]].round(3))
    print(pd.DataFrame(ev).round(3))


if __name__ == "__main__":
    main()

"""Equifinalidad de M2 (enunciado 6.3, hipotesis H17): muestreo independiente de la calibracion.

2000 juegos por hipercubo latino (scipy.stats.qmc, semilla 42) dentro de parametros/rangos_M2.csv (6 parametros de M2, sin
Nash); se descartan los que no cumplen k2 < k1. Cada juego corre 1998-2022 (1998 = calentamiento, SM0 = FC/2, U0 = L0 = 0).
Aceptable: NSE en el bloque A (1999-2010) >= NSE optimo de V1 en A - 0.06. Si salen menos de 20 se amplia la muestra
(se duplica con la misma semilla hasta 20 aceptables o 16 000 juegos).
Reporta: numero y % de aceptables, dispersion de cada parametro entre aceptables (IQR/rango y min-max/rango del CSV),
correlaciones (Pearson y Spearman) y envolventes (min-max dia a dia) de q, ET real y SM en el bloque B, con su ancho relativo.
Las envolventes son rangos entre juegos aceptables, no intervalos de confianza. Ademas de min-max, la envolvente 5-95 %\n(percentiles 5 y 95 entre aceptables, dia a dia; D-M2d).
Prueba de robustez (D-M2c): python codigo/20_equifinalidad_m2.py 200000 -> mismo metodo y semilla, salidas con sufijo _200k
(la muestra de 2000 es la oficial de H17); en envolventes solo se guardan los aceptables.
Uso: python codigo/20_equifinalidad_m2.py [N]   Salidas (resultados/m2/): equifinalidad_muestra{sufijo}.csv, equifinalidad_resumen{sufijo}.csv,
  equifinalidad_correlaciones{sufijo}.csv, equifinalidad_envolventes_B{sufijo}.csv (diario)
"""
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy.stats import qmc

import forzantes as f
from metricas import nse
from modelo_m2 import PARAMETROS, simular_m2

SEMILLA = 42
N0, N_MAX, MARGEN, MIN_ACEPT = 2000, 16000, 0.06, 20
A, B = ("1999-01-01", "2010-12-31"), ("2011-01-01", "2022-12-31")
SALIDA = f.RAIZ / "resultados/m2"


FZ = None


def _simular_nse(args):
    """NSE en A de un bloque de juegos (para el Pool; cada proceso lee los forzantes una vez)."""
    filas, en_A, q_obs_A = args
    out = []
    for fila in filas:
        par = dict(zip(PARAMETROS, fila))
        s = simular_m2(FZ.P, FZ.ETp, par, SM0=par["FC"] / 2, U0=0.0, L0=0.0)
        out.append(nse(s.q.to_numpy()[en_A], q_obs_A))
    return out


def _iniciar():
    global FZ
    FZ = pd.read_csv(f.RAIZ / "resultados/forzantes/forzantes_cuenca_diaria.csv", parse_dates=["fecha"], index_col="fecha")


def main(N0=N0):
    fz = pd.read_csv(f.RAIZ / "resultados/forzantes/forzantes_cuenca_diaria.csv", parse_dates=["fecha"], index_col="fecha")
    rg = pd.read_csv(f.RAIZ / "parametros/rangos_M2.csv", index_col="parametro").loc[list(PARAMETROS)]
    nse_v1 = float(pd.read_csv(SALIDA / "calibracion_V1.csv", index_col=0)["valor"]["cal_NSE"])
    umbral = nse_v1 - MARGEN
    en_A, en_B = (fz.index >= A[0]) & (fz.index <= A[1]), (fz.index >= B[0]) & (fz.index <= B[1])
    q_obs_A = fz.q_obs[en_A].to_numpy()
    n = N0
    sufijo = "" if N0 == 2000 else f"_{N0 // 1000}k"
    while True:
        u = qmc.LatinHypercube(d=len(PARAMETROS), seed=SEMILLA).random(n)
        x = qmc.scale(u, rg.minimo.to_numpy(), rg.maximo.to_numpy())
        m = pd.DataFrame(x, columns=list(PARAMETROS))
        m["k2_menor_k1"] = m.k2 < m.k1
        m["NSE_A"] = np.nan
        validos = m.index[m.k2_menor_k1]
        trozos = np.array_split(validos, max(1, len(validos) // 500))
        with Pool(initializer=_iniciar) as pool:
            res_nse = pool.map(_simular_nse, [([tuple(m.loc[t, list(PARAMETROS)].to_numpy()) for t in tr], en_A, q_obs_A)
                                             for tr in trozos])
        m.loc[validos, "NSE_A"] = np.concatenate(res_nse)
        m["aceptable"] = m.NSE_A >= umbral
        if m.aceptable.sum() >= MIN_ACEPT or n >= N_MAX:
            break
        n *= 2
    ac = m[m.aceptable]
    (m if N0 == 2000 else m[m.aceptable]).round(6).to_csv(
        SALIDA / f"equifinalidad_muestra{sufijo}.csv", index=False)
    res = {"juegos_muestreados": n, "validos_k2_menor_k1": int(m.k2_menor_k1.sum()), "NSE_V1_A": nse_v1, "umbral_NSE_A": umbral,
           "aceptables": len(ac), "aceptables_pct_de_validos": 100 * len(ac) / m.k2_menor_k1.sum(),
           "aceptables_pct_de_muestreados": 100 * len(ac) / n, "NSE_A_max_muestra": m.NSE_A.max(), "semilla": SEMILLA}
    for p in PARAMETROS:
        r = rg.at[p, "maximo"] - rg.at[p, "minimo"]
        q1, q3 = ac[p].quantile([0.25, 0.75])
        res[f"{p}_IQR_sobre_rango"] = (q3 - q1) / r
        res[f"{p}_minmax_sobre_rango"] = (ac[p].max() - ac[p].min()) / r
        res[f"{p}_min"], res[f"{p}_mediana"], res[f"{p}_max"] = ac[p].min(), ac[p].median(), ac[p].max()
    # envolventes en B
    qs, es, sms = [], [], []
    for _, fila in ac.iterrows():
        par = {p: fila[p] for p in PARAMETROS}
        s = simular_m2(fz.P, fz.ETp, par, SM0=par["FC"] / 2, U0=0.0, L0=0.0).loc[B[0]:B[1]]
        qs.append(s.q.to_numpy()); es.append(s.E.to_numpy()); sms.append(s.SM.to_numpy())
    idx = fz.index[en_B]
    env = pd.DataFrame(index=idx)
    for nom, a in (("q", qs), ("ET", es), ("SM", sms)):
        a = np.array(a)
        env[f"{nom}_min"], env[f"{nom}_mediana"], env[f"{nom}_max"] = a.min(0), np.median(a, 0), a.max(0)
        env[f"{nom}_p05"], env[f"{nom}_p95"] = np.percentile(a, 5, axis=0), np.percentile(a, 95, axis=0)   # D-M2d
        res[f"{nom}_p05p95_ancho_rel_diario"] = float((env[f"{nom}_p95"] - env[f"{nom}_p05"]).mean() / np.median(a, 0).mean())
        mm = a.mean(1)
        res[f"{nom}_media_B_p05"], res[f"{nom}_media_B_p95"] = np.percentile(mm, 5), np.percentile(mm, 95)
        res[f"{nom}_media_B_p05p95_ancho_rel"] = (res[f"{nom}_media_B_p95"] - res[f"{nom}_media_B_p05"]) / np.median(mm)
        # ancho relativo: promedio del ancho (max-min) sobre el promedio de la mediana; y del ancho del promedio de B
        res[f"{nom}_ancho_rel_diario"] = float((a.max(0) - a.min(0)).mean() / np.median(a, 0).mean())
        medias = a.mean(1)
        res[f"{nom}_media_B_min"], res[f"{nom}_media_B_max"] = medias.min(), medias.max()
        res[f"{nom}_media_B_ancho_rel"] = (medias.max() - medias.min()) / np.median(medias)
    env["q_obs"] = fz.q_obs[en_B]
    env.round(5).to_csv(SALIDA / f"equifinalidad_envolventes_B{sufijo}.csv")
    c = pd.concat({"pearson": ac[list(PARAMETROS)].corr(), "spearman": ac[list(PARAMETROS)].corr("spearman")})
    c.round(3).to_csv(SALIDA / f"equifinalidad_correlaciones{sufijo}.csv")
    pd.Series(res).to_frame("valor").to_csv(SALIDA / f"equifinalidad_resumen{sufijo}.csv")
    pd.set_option("display.width", 200)
    print(pd.Series(res).to_string()); print(c.round(2).to_string())


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else N0)

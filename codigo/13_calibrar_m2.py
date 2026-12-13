"""Calibracion de M2 (seccion 5 del enunciado): V1, V2, V3, V4 y KGE.

  V1   calibra en A (1999-2010) con NSE, valida en B (2011-2022)
  V2   calibra en B con NSE, valida en A
  V3   calibra en los anos humedos con NSE, valida en los secos
  V4   calibra en los anos secos con NSE, valida en los humedos
  KGE  calibra en A con KGE, evalua en B

1998 es calentamiento y nunca entra a las metricas. Cada simulacion corre 1998-2022 completa y continua desde los
mismos estados iniciales (SM0 = FC/2, U0 = L0 = 0); las metricas se calculan solo en el bloque y en dias con Q.
El bloque de validacion nunca entra a la funcion objetivo. Rangos: parametros/rangos_M2.csv (k2 < k1 se exige
con una penalizacion: si k2 >= k1 el juego se descarta con objetivo 10, sin simular).
Anos humedos y secos (V3, V4): terciles de P anual, como pide el enunciado (5.1). Los experimentos de 5.1 son
diagnosticos, no un conjunto de prueba ciego nuevo.

Optimizador: differential_evolution (scipy), igual que M1, con semilla fija.

Uso:
  python codigo/13_calibrar_m2.py V1               corrida real (exige la hipotesis de ese experimento con commit)
  python codigo/13_calibrar_m2.py V1 --sintetico   prueba: calibra contra un caudal fabricado con parametros conocidos
Salidas (resultados/m2/): calibracion_<exp>[_sintetico].csv, m2_<exp>_diaria[_sintetico].csv,
  evaluaciones_<exp>[_sintetico].csv, historial_de_<exp>[_sintetico].csv
"""
import subprocess
import sys

import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution

import forzantes as f
from balance import residuo_diario, resumen
from metricas import kge, metricas_todas, nse
from modelo_m2 import PARAMETROS, simular_m2

SEMILLA = 42  # antes 20261206; Juan pidio semilla 42 en todo el repo (D-SEM1)
POBLACION_POR_PARAMETRO = 10     # popsize de scipy: 10 x 6 parametros = 60 juegos por generacion
GENERACIONES_MAX = 200           # presupuesto maximo = 60 x (200 + 1) = 12 060 simulaciones
TOLERANCIA = 1e-6
CALENTAMIENTO_FIN = "1998-12-31"
BLOQUE_A = ("1999-01-01", "2010-12-31")
BLOQUE_B = ("2011-01-01", "2022-12-31")
PARAMETROS_SINTETICOS = {"FC": 300.0, "beta": 2.5, "LP": 0.6, "PERC": 1.5, "k1": 0.3, "k2": 0.015}
HIPOTESIS = {"V1": "H10_M2_V1.md", "V2": "H11_M2_V2.md", "V3": "H12_M2_V3.md", "V4": "H13_M2_V4.md",
             "KGE": "H14_M2_KGE.md"}
SALIDA = f.RAIZ / "resultados/m2"


PARTICION_HUMEDO_SECO = "tercios"   # lo fija el enunciado (5.1): terciles inferior y superior de P anual


def anos_humedos_secos(P):
    """Ordena 1999-2022 por P anual de cuenca. "tercios": los 8 mas humedos y los 8 mas secos (los 8 del medio no
    entran ni a calibracion ni a validacion); "mediana": 12 y 12. Se ordena por P (el forzante), no por Q observado."""
    sin_cal = P[P.index > CALENTAMIENTO_FIN]
    anual = sin_cal.groupby(sin_cal.index.year).sum()
    orden = list(anual.sort_values(ascending=False).index)
    n = len(orden) // 3 if PARTICION_HUMEDO_SECO == "tercios" else len(orden) // 2
    return sorted(orden[:n]), sorted(orden[-n:])


def mascaras(exp, idx, P):
    """Devuelve (en_calibracion, en_validacion) como arreglos booleanos sobre las fechas."""
    en_A = (idx >= BLOQUE_A[0]) & (idx <= BLOQUE_A[1])
    en_B = (idx >= BLOQUE_B[0]) & (idx <= BLOQUE_B[1])
    humedos, secos = anos_humedos_secos(P)
    en_H, en_S = np.isin(idx.year, humedos), np.isin(idx.year, secos)
    return {"V1": (en_A, en_B), "V2": (en_B, en_A), "V3": (en_H, en_S), "V4": (en_S, en_H),
            "KGE": (en_A, en_B)}[exp]


def hipotesis_registrada(exp):
    ruta = f.RAIZ / "hipotesis" / HIPOTESIS[exp]
    if not ruta.exists():
        return False
    sin_commit = subprocess.run(["git", "status", "--porcelain", str(ruta)], cwd=f.RAIZ,
                                capture_output=True, text=True).stdout.strip()
    return "PENDIENTE" not in ruta.read_text(encoding="utf-8") and not sin_commit


def iniciales(par):
    return {"SM0": par["FC"] / 2, "U0": 0.0, "L0": 0.0}


def main(exp, sintetico):
    if exp not in HIPOTESIS:
        sys.exit(f"experimento desconocido: {exp} (opciones: {', '.join(HIPOTESIS)})")
    if not sintetico and not hipotesis_registrada(exp):
        sys.exit(f"Falta la hipotesis: llena hipotesis/{HIPOTESIS[exp]} y haz commit antes de calibrar (3B.2).")

    fz = pd.read_csv(f.RAIZ / "resultados/forzantes/forzantes_cuenca_diaria.csv", parse_dates=["fecha"],
                     index_col="fecha")
    if sintetico:   # caudal "observado" fabricado con M2 y parametros conocidos, con los huecos del Q real
        q = simular_m2(fz.P, fz.ETp, PARAMETROS_SINTETICOS, **iniciales(PARAMETROS_SINTETICOS)).q
        fz["q_obs"] = q.where(fz.q_obs.notna())
    rangos = pd.read_csv(f.RAIZ / "parametros/rangos_M2.csv", index_col="parametro")
    limites = [(rangos.at[p, "minimo"], rangos.at[p, "maximo"]) for p in PARAMETROS]
    en_cal, en_val = mascaras(exp, fz.index, fz.P)
    q_obs_cal = fz.q_obs[en_cal].to_numpy()
    funcion = kge if exp == "KGE" else nse

    evaluaciones = []

    def objetivo(x):
        par = dict(zip(PARAMETROS, x))
        if par["k2"] >= par["k1"]:
            evaluaciones.append((*x, np.nan))
            return 10.0
        q_sim = simular_m2(fz.P, fz.ETp, par, **iniciales(par)).q.to_numpy()
        valor = funcion(q_sim[en_cal], q_obs_cal)
        evaluaciones.append((*x, valor))
        return 1 - valor

    historial = []

    def anotar_generacion(intermediate_result):   # scipy la llama al final de cada generacion (nombre obligatorio)
        historial.append(1 - intermediate_result.fun)

    res = differential_evolution(objetivo, limites, seed=SEMILLA, popsize=POBLACION_POR_PARAMETRO,
                                 maxiter=GENERACIONES_MAX, tol=TOLERANCIA, polish=False,
                                 callback=anotar_generacion)
    par = dict(zip(PARAMETROS, res.x))

    sim = simular_m2(fz.P, fz.ETp, par, **iniciales(par))
    sim["q_obs"] = fz.q_obs
    bal = resumen(residuo_diario([sim.P], [sim.E, sim.q], sim.SM_ini + sim.U_ini + sim.L_ini, sim.SM + sim.U + sim.L))
    assert bal["cierra"], bal
    m_cal = metricas_todas(sim.q[en_cal], sim.q_obs[en_cal])
    m_val = metricas_todas(sim.q[en_val], sim.q_obs[en_val])

    sufijo = "_sintetico" if sintetico else ""
    fila = {"experimento": exp, "modo": "sintetico" if sintetico else "real", "objetivo": funcion.__name__.upper(),
            **par, "semilla": SEMILLA, "popsize": POBLACION_POR_PARAMETRO, "generaciones_max": GENERACIONES_MAX,
            "tol": TOLERANCIA, "generaciones": res.nit, "simulaciones": res.nfev, "convergio": res.success,
            "mensaje": res.message, **{f"cal_{k}": v for k, v in m_cal.items()},
            **{f"val_{k}": v for k, v in m_val.items()},
            "E_mm_ano": sim.E[sim.index > CALENTAMIENTO_FIN].mean() * 365.25,
            "qb_sobre_q": sim.qb[sim.index > CALENTAMIENTO_FIN].sum() / sim.q[sim.index > CALENTAMIENTO_FIN].sum(),
            "residuo_max_abs_mm": bal["max_abs_mm"]}
    if exp in ("V3", "V4"):
        humedos, secos = anos_humedos_secos(fz.P)
        fila["anos_humedos"], fila["anos_secos"] = " ".join(map(str, humedos)), " ".join(map(str, secos))
    if sintetico:
        fila.update({f"{p}_verdadero": v for p, v in PARAMETROS_SINTETICOS.items()})
        # HBV tiene 6 parametros y puede haber equifinalidad: la prueba exige que el ajuste sea casi perfecto;
        # la distancia a los parametros verdaderos se reporta, no se exige
        assert m_cal["NSE"] > 0.999, fila
    SALIDA.mkdir(parents=True, exist_ok=True)
    pd.Series(fila).to_frame("valor").to_csv(SALIDA / f"calibracion_{exp}{sufijo}.csv")
    sim.round(6).to_csv(SALIDA / f"m2_{exp}_diaria{sufijo}.csv")
    pd.DataFrame(evaluaciones, columns=[*PARAMETROS, "objetivo_cal"]).round(6).to_csv(
        SALIDA / f"evaluaciones_{exp}{sufijo}.csv", index=False)
    pd.Series(historial, name="mejor_objetivo_cal").rename_axis("generacion").to_csv(
        SALIDA / f"historial_de_{exp}{sufijo}.csv")
    print(pd.Series(fila).to_string())


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(args[0] if args else "V1", sintetico="--sintetico" in sys.argv)

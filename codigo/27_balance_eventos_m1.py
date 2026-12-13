"""Balance de masa de M1 por bloque y por evento (seccion 6.0 del enunciado), con los parametros calibrados en V1.

Lee la serie guardada resultados/m1/m1_v1_diaria.csv (S_ini, P, E, q, S, q_obs) y recalcula el balance FUERA del
modelo con codigo/balance.py: residuo(t) = P - E - q - (S_fin - S_ini). M1 tiene un solo compartimiento (S), asi que
la tabla "por compartimiento" es la del tanque S en cada bloque.

Evento (D-M1g, propuesto): en esta cuenca llueve casi todos los dias (P media de 6.4 mm/dia), asi que "dias seguidos con
lluvia" une meses enteros en un solo evento. Por eso un evento es el dia de mayor lluvia de una tormenta, con una ventana de
2 dias antes y 7 despues para incluir la respuesta del caudal. Se toman los 10 dias de mayor P (separados al menos 10 dias
entre si). Los dias pico se buscan solo despues del calentamiento (1999-2022): en 1998 S todavia depende de S0 = 0
(Juan, 2026-12-13).

Tolerancia: la serie guardada tiene 6 decimales, y el residuo suma tres terminos redondeados; por eso aqui se usa 5e-6 mm/dia
(la simulacion sin redondear cierra a 1e-9, ver 10_calibrar_m1.py).

Salidas (resultados/m1/): balance_bloques_m1.csv, balance_eventos_m1.csv
Uso: python codigo/27_balance_eventos_m1.py
"""
import numpy as np
import pandas as pd

import forzantes as f
from balance import residuo_diario, resumen

N_EVENTOS = 10
SEPARACION_MINIMA_DIAS = 10  # dos eventos no pueden tener su dia pico a menos de esto
DIAS_ANTES, DIAS_DESPUES = 2, 7
TOL_SERIE_GUARDADA_MM = 5e-6
CALENTAMIENTO_FIN = "1998-12-31"   # los eventos no pueden tener su dia pico en el ano de calentamiento
BLOQUES = {"calentamiento 1998": ("1998-01-01", "1998-12-31"), "A 1999-2010": ("1999-01-01", "2010-12-31"),
           "B 2011-2022": ("2011-01-01", "2022-12-31"), "todo 1998-2022": ("1998-01-01", "2022-12-31")}
SALIDA = f.RAIZ / "resultados/m1"

serie = pd.read_csv(SALIDA / "m1_v1_diaria.csv", parse_dates=["fecha"], index_col="fecha")


def balance_de(tramo):
    """Suma de flujos del tramo y residuo diario recalculado con las series guardadas."""
    residuo_mm = residuo_diario([tramo.P], [tramo.E, tramo.q], tramo.S_ini, tramo.S)
    cierre = resumen(residuo_mm, TOL_SERIE_GUARDADA_MM)
    return {"dias": len(tramo), "P_mm": tramo.P.sum(), "E_mm": tramo.E.sum(), "q_mm": tramo.q.sum(),
            "dS_mm": tramo.S.iloc[-1] - tramo.S_ini.iloc[0], "residuo_acumulado_mm": cierre["acumulado_mm"],
            "residuo_max_abs_mm": cierre["max_abs_mm"], "cierra": cierre["cierra"]}


def buscar_dias_pico(P_mm_dia):
    """Posiciones de los N dias de mayor lluvia, de mayor a menor, sin dos picos a menos de SEPARACION_MINIMA_DIAS.
    Solo dias despues del calentamiento (en 1998 el tanque todavia depende de S0 = 0)."""
    despues_de_calentamiento = (P_mm_dia.index > CALENTAMIENTO_FIN)
    picos = []
    for posicion in np.argsort(-P_mm_dia.to_numpy()):
        if not despues_de_calentamiento[posicion]:
            continue
        if all(abs(posicion - otro) >= SEPARACION_MINIMA_DIAS for otro in picos):
            picos.append(int(posicion))
        if len(picos) == N_EVENTOS:
            break
    return picos


# ---- por bloque (compartimiento S)
filas_bloque = []
for nombre, (desde, hasta) in BLOQUES.items():
    filas_bloque.append({"bloque": nombre, **balance_de(serie.loc[desde:hasta])})
bloques = pd.DataFrame(filas_bloque)
bloques.round(6).to_csv(SALIDA / "balance_bloques_m1.csv", index=False)

# ---- por evento
filas_evento = []
for pico in sorted(buscar_dias_pico(serie.P)):
    tramo = serie.iloc[max(pico - DIAS_ANTES, 0): pico + DIAS_DESPUES + 1]
    filas_evento.append({"dia_pico": serie.index[pico].date(), "P_pico_mm": serie.P.iloc[pico],
                         "inicio": tramo.index[0].date(), "fin": tramo.index[-1].date(), **balance_de(tramo),
                         "S_ini_mm": tramo.S_ini.iloc[0], "S_fin_mm": tramo.S.iloc[-1],
                         "q_pico_sim_mm_dia": tramo.q.max(), "q_pico_obs_mm_dia": tramo.q_obs.max()})
eventos = pd.DataFrame(filas_evento)
eventos["q_sobre_P"] = eventos.q_mm / eventos.P_mm
eventos.round(4).to_csv(SALIDA / "balance_eventos_m1.csv", index=False)

print(bloques.round(3).to_string(index=False))
print(eventos[["dia_pico", "P_pico_mm", "P_mm", "E_mm", "q_mm", "dS_mm", "residuo_max_abs_mm", "q_sobre_P",
               "q_pico_sim_mm_dia", "q_pico_obs_mm_dia"]].round(2).to_string(index=False))
assert bloques.cierra.all() and eventos.cierra.all(), "el balance no cierra con la tolerancia"
print(f"\nTodo cierra con tolerancia {TOL_SERIE_GUARDADA_MM} mm/dia")

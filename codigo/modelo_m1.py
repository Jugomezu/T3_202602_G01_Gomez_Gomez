"""M1: embalse lineal de un tanque (enunciado T3, seccion 3.1). Paso diario, todo en mm/dia.

Ecuaciones, en este orden (la lluvia entra primero, luego ET, luego descarga):
    W    = S(t-1) + P(t)                     agua disponible en el dia
    E    = min[W, ETp * min(1, W/Sc)]        ET real: limitada por agua y por almacenamiento
    q    = k * (W - E)                       descarga: fraccion k de lo que queda
    S(t) = W - E - q                         almacenamiento al final del dia

Parametros libres: Sc (mm, 10-1000) y k (1/dia, 0.001-0.99).

El balance de masa NO se calcula aqui: se revisa aparte con las series guardadas (balance.py).
"""
import numpy as np
import pandas as pd


def paso_m1(S, P, ETp, k, Sc):
    """Un dia de M1. Recibe S del dia anterior; devuelve (S_nuevo, E, q) en mm."""
    if S < 0 or P < 0 or ETp < 0:
        raise ValueError(f"entradas negativas: S={S}, P={P}, ETp={ETp}")
    if Sc <= 0 or not (0 <= k <= 1):
        raise ValueError(f"parametros fuera de rango: Sc={Sc}, k={k}")

    W = S + P                              # 1. entra la lluvia
    E = min(W, ETp * min(1.0, W / Sc))     # 2. sale la ET real
    q = k * (W - E)                        # 3. sale la descarga
    S_nuevo = W - E - q                    # 4. lo que queda
    return S_nuevo, E, q


def simular_m1(P, ETp, k, Sc, S0=0.0):
    """Corre M1 dia a dia. P y ETp: series diarias (mm) con el mismo indice de fechas, sin huecos.

    Devuelve un DataFrame con todas las variables de cada dia: S_ini, P, ETp, E, q, S (S = final del dia).
    """
    P = pd.Series(P, dtype=float)
    ETp = pd.Series(ETp, dtype=float, index=P.index)
    if P.isna().any() or ETp.isna().any():
        raise ValueError("P o ETp tienen huecos: el modelo no rellena forzantes")

    n_dias = len(P)
    P_mm, ETp_mm = P.to_numpy(), ETp.to_numpy()   # arreglos simples: el ciclo corre ~10 veces mas rapido
    S_ini, E, q, S_fin = np.empty(n_dias), np.empty(n_dias), np.empty(n_dias), np.empty(n_dias)
    S = S0
    for t in range(n_dias):
        S_ini[t] = S
        S, E[t], q[t] = paso_m1(S, float(P_mm[t]), float(ETp_mm[t]), k, Sc)
        S_fin[t] = S

    return pd.DataFrame({"S_ini": S_ini, "P": P.values, "ETp": ETp.values,
                         "E": E, "q": q, "S": S_fin}, index=P.index)

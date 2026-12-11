"""M2: HBV simplificado, sin nieve (enunciado T3, seccion 3.2). Paso diario, todo en mm/dia.

Tres tanques: suelo SM, respuesta rapida U y respuesta lenta L. Los estados sin prima son los del final del dia
anterior. Ecuaciones, en este orden:
    R   = P * (SM/FC)**beta                  recarga: la fraccion de lluvia que el suelo no retiene
    W   = SM + P - R                         agua en el suelo antes de ET
    X   = max(0, W - FC);  W = min(W, FC)    exceso por saturacion (va a U)
    E   = min[W, ETp * min(1, W/(LP*FC))]    ET real
    SM' = W - E
    U*  = U + R + X
    D   = min(PERC, U*)                      percolacion de U a L
    qr  = k1 * (U* - D);   U' = U* - D - qr  flujo rapido
    L*  = L + D;  qb = k2 * L*;  L' = L* - qb flujo base
    q   = qr + qb

Parametros libres (6): FC (mm, 30-800 en parametros/rangos_M2.csv; el enunciado sugiere 20-800), beta (0.5-6), LP (0.1-1), PERC (mm/dia, 0-10), k1 (0.01-0.99),
k2 (0.001-0.3) con k2 < k1.

paso_m2 no conoce el area ni las fechas: M4 la llama una vez por unidad con su propio P y ETp.
El balance de masa NO se calcula aqui: se revisa aparte con las series guardadas (balance.py).
"""
import numpy as np
import pandas as pd

PARAMETROS = ("FC", "beta", "LP", "PERC", "k1", "k2")
ESTADOS = ("SM", "U", "L")
FLUJOS = ("R", "X", "E", "D", "qr", "qb", "q")


def revisar_parametros(FC, beta, LP, PERC, k1, k2):
    """Error si algun parametro no tiene sentido fisico (no se recorta nada)."""
    if FC <= 0 or beta <= 0 or not (0 < LP <= 1) or PERC < 0:
        raise ValueError(f"parametros fuera de rango: FC={FC}, beta={beta}, LP={LP}, PERC={PERC}")
    if not (0 <= k2 < k1 <= 1):
        raise ValueError(f"se exige 0 <= k2 < k1 <= 1: k1={k1}, k2={k2}")


def paso_m2(SM, U, L, P, ETp, FC, beta, LP, PERC, k1, k2):
    """Un dia de M2. Recibe los estados del dia anterior; devuelve un dict con estados nuevos y flujos (mm)."""
    if min(SM, U, L, P, ETp) < 0 or SM > FC:
        raise ValueError(f"entradas invalidas: SM={SM}, U={U}, L={L}, P={P}, ETp={ETp}, FC={FC}")
    revisar_parametros(FC, beta, LP, PERC, k1, k2)

    R = P * (SM / FC) ** beta                     # 1. recarga
    W = SM + P - R                                # 2. agua en el suelo
    X = max(0.0, W - FC)                          # 3. exceso por saturacion
    W = W - X                                     #    (= min(W, FC))
    E = min(W, ETp * min(1.0, W / (LP * FC)))     # 4. ET real
    SM_n = W - E                                  # 5. suelo al final del dia
    U_ast = U + R + X                             # 6. tanque rapido
    D = min(PERC, U_ast)                          # 7. percolacion
    qr = k1 * (U_ast - D)                         # 8. flujo rapido
    U_n = U_ast - D - qr
    L_ast = L + D                                 # 9. tanque lento
    qb = k2 * L_ast
    L_n = L_ast - qb
    return {"SM": SM_n, "U": U_n, "L": L_n,
            "R": R, "X": X, "E": E, "D": D, "qr": qr, "qb": qb, "q": qr + qb}


def simular_m2(P, ETp, par, SM0=0.0, U0=0.0, L0=0.0):
    """Corre M2 dia a dia. P y ETp: series diarias (mm) sin huecos; par: dict con los 6 parametros.

    Devuelve un DataFrame con todo lo de cada dia: SM_ini, U_ini, L_ini, P, ETp, flujos y estados finales.
    """
    P = pd.Series(P, dtype=float)
    ETp = pd.Series(ETp, dtype=float, index=P.index)
    if P.isna().any() or ETp.isna().any():
        raise ValueError("P o ETp tienen huecos: el modelo no rellena forzantes")
    par = {k: float(par[k]) for k in PARAMETROS}

    filas = []
    est = {"SM": SM0, "U": U0, "L": L0}
    for p, e in zip(P.values, ETp.values):
        dia = paso_m2(est["SM"], est["U"], est["L"], p, e, **par)
        filas.append({"SM_ini": est["SM"], "U_ini": est["U"], "L_ini": est["L"], "P": p, "ETp": e, **dia})
        est = dia
    return pd.DataFrame(filas, index=P.index)

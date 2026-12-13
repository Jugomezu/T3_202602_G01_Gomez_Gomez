"""Tabla de pruebas fisicas de 3A.4: para cada prueba, entradas, resultado esperado y resultado obtenido.

Repite los mismos escenarios de `codigo/pruebas/test_m1.py` y `test_m2.py` (que son los que fallan si algo se
rompe) pero imprime los numeros, para que la tabla del informe muestre lo obtenido y no solo "paso".
La prueba de unidades semidistribuidas identicas (M4 reproduce M2) va con M4.
Salida: resultados/pruebas/tabla_pruebas_fisicas.csv
Uso: python codigo/22_tabla_pruebas_fisicas.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

from balance import residuo_diario, resumen, TOL_MM
from modelo_m1 import simular_m1, paso_m1
from modelo_m2 import paso_m2, simular_m2

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "resultados" / "pruebas"

# Parametros de prueba de M2 (los mismos de test_m2.py; no son los calibrados)
PAR = {"FC": 200.0, "beta": 2.0, "LP": 0.7, "PERC": 2.0, "k1": 0.2, "k2": 0.02}


def fila(modelo, prueba, entradas, esperado, obtenido, cumple):
    return {"modelo": modelo, "prueba": prueba, "entradas": entradas, "esperado": esperado,
            "obtenido": obtenido, "cumple": "si" if cumple else "NO"}


def pruebas():
    filas = []

    # 1. Sin lluvia, sin ET y sin almacenamiento: no aparece agua
    m1 = simular_m1(np.zeros(30), np.zeros(30), k=0.3, Sc=100)
    m2 = simular_m2(np.zeros(30), np.zeros(30), PAR)
    maximo_m1_mm = float(m1[["E", "q", "S"]].abs().max().max())
    maximo_m2_mm = float(m2.drop(columns=["P", "ETp"]).abs().max().max())
    filas.append(fila("M1", "Sin lluvia, ET ni almacenamiento", "30 dias, P = ETp = 0, S0 = 0",
                      "todo en 0", f"max |E, q, S| = {maximo_m1_mm:g} mm", maximo_m1_mm == 0))
    filas.append(fila("M2", "Sin lluvia, ET ni almacenamiento", "30 dias, P = ETp = 0, SM0 = U0 = L0 = 0",
                      "todo en 0", f"max |estados y flujos| = {maximo_m2_mm:g} mm", maximo_m2_mm == 0))

    # 2. Sin lluvia, con almacenamiento y ET = 0: el caudal sale solo de lo almacenado
    m1 = simular_m1(np.zeros(10), np.zeros(10), k=0.2, Sc=100, S0=100)
    vaciado_m1_mm = 100 - m1.S.iloc[-1]
    filas.append(fila("M1", "Sin lluvia, con almacenamiento, ET = 0", "10 dias, S0 = 100 mm, k = 0.2",
                      "suma de q = lo que bajo S", f"suma q = {m1.q.sum():.6f}; bajo S = {vaciado_m1_mm:.6f} mm",
                      abs(m1.q.sum() - vaciado_m1_mm) < 1e-9))
    m2 = simular_m2(np.zeros(60), np.zeros(60), PAR, SM0=120, U0=30, L0=80)
    vaciado_m2_mm = (120 + 30 + 80) - (m2.SM + m2.U + m2.L).iloc[-1]
    filas.append(fila("M2", "Sin lluvia, con almacenamiento, ET = 0", "60 dias, SM0 = 120, U0 = 30, L0 = 80 mm",
                      "suma de q = lo que bajo SM+U+L; SM no cambia (R = 0)",
                      f"suma q = {m2.q.sum():.6f}; bajo = {vaciado_m2_mm:.6f} mm; SM final = {m2.SM.iloc[-1]:g}",
                      abs(m2.q.sum() - vaciado_m2_mm) < 1e-9 and m2.SM.iloc[-1] == 120))

    # 3. Demanda mayor que el agua disponible: no hay estados negativos ni ET de agua que no existe
    S, E, q = paso_m1(S=1.0, P=0.5, ETp=50.0, k=0.5, Sc=1.0)
    filas.append(fila("M1", "ETp mayor que el agua", "S = 1, P = 0.5, ETp = 50 mm",
                      "E <= W = 1.5; S >= 0", f"E = {E:g}, q = {q:g}, S = {S:g} mm", E <= 1.5 and S >= 0))
    d = paso_m2(SM=1.0, U=0, L=0, P=0.5, ETp=50.0, **PAR)
    filas.append(fila("M2", "ETp mayor que el agua", "SM = 1, U = L = 0, P = 0.5, ETp = 50 mm",
                      "E <= 1.5; todo >= 0", f"E = {d['E']:.4f}, SM = {d['SM']:.4f}, min = {min(d.values()):g} mm",
                      d["E"] <= 1.5 and min(d.values()) >= 0))

    # 4. Mismo pulso en suelo seco y humedo: mas escorrentia rapida con suelo humedo
    resultados = {nombre: paso_m2(SM=sm, U=0, L=0, P=40.0, ETp=0, **PAR)
                  for nombre, sm in (("seco", 0.0), ("medio", 100.0), ("humedo", 200.0))}
    texto = "; ".join(f"{n}: R = {r['R']:g}, SM = {r['SM']:g}" for n, r in resultados.items())
    filas.append(fila("M2", "Mismo pulso en suelo seco y humedo", "P = 40 mm, SM = 0, 100 y 200 mm (FC = 200, beta = 2)",
                      "R = P (SM/FC)^beta: 0, 10 y 40 mm", texto,
                      resultados["seco"]["R"] == 0 and abs(resultados["medio"]["R"] - 10) < 1e-12
                      and resultados["humedo"]["R"] == 40))

    # 5. Percolacion cero: L no recibe nada y solo drena lo inicial
    m2 = simular_m2(np.full(50, 10.0), np.full(50, 2.0), {**PAR, "PERC": 0.0}, SM0=150, L0=40)
    L_teorico_mm = 40 * (1 - PAR["k2"]) ** 50
    filas.append(fila("M2", "Percolacion cero", "50 dias, P = 10, ETp = 2, PERC = 0, L0 = 40 mm",
                      f"D = 0; L(50) = 40 (1-k2)^50 = {L_teorico_mm:.4f} mm",
                      f"max D = {m2.D.max():g}; L(50) = {m2.L.iloc[-1]:.4f} mm",
                      m2.D.max() == 0 and abs(m2.L.iloc[-1] - L_teorico_mm) < 1e-9))

    # 6. Residuo de masa diario por compartimento, con las series guardadas (fuera del paso)
    rng = np.random.default_rng(42)
    P = rng.exponential(8, 9000) * (rng.random(9000) < 0.6)
    m2 = simular_m2(P, rng.uniform(2, 5, 9000), PAR, SM0=100, U0=10, L0=60)
    residuos = {
        "SM": residuo_diario([m2.P], [m2.R, m2.X, m2.E], m2.SM_ini, m2.SM),
        "U": residuo_diario([m2.R, m2.X], [m2.D, m2.qr], m2.U_ini, m2.U),
        "L": residuo_diario([m2.D], [m2.qb], m2.L_ini, m2.L),
        "total": residuo_diario([m2.P], [m2.E, m2.q], m2.SM_ini + m2.U_ini + m2.L_ini, m2.SM + m2.U + m2.L),
    }
    texto = "; ".join(f"{t}: {np.abs(r).max():.1e}" for t, r in residuos.items())
    filas.append(fila("M2", "Residuo de masa diario por compartimento", "9000 dias de lluvia y ETp al azar (semilla 42)",
                      f"|residuo| <= {TOL_MM:g} mm/dia en SM, U, L y total", f"max |residuo| (mm/dia): {texto}",
                      all(resumen(r)["cierra"] for r in residuos.values())))
    return pd.DataFrame(filas)


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    tabla = pruebas()
    tabla.to_csv(SALIDA / "tabla_pruebas_fisicas.csv", index=False)
    print(tabla.to_string(index=False))
    print("->", SALIDA / "tabla_pruebas_fisicas.csv")

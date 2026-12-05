"""Traza a mano de M1 en Excel: tormenta sintetica del laboratorio 1 (50 mm el dia 1, S0 = 0, ETp = 2 mm/dia).

La hoja recalcula cada dia con formulas de Excel (columnas B-G) y pone al lado lo que da simular_m1 (H-J) y la
diferencia (K). Sirve para revisar las ecuaciones sin leer el codigo.
Salida: auditoria/traza_m1_tormenta.xlsx        Uso: python codigo/05_traza_m1_excel.py
"""
from pathlib import Path

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font

from modelo_m1 import simular_m1

RAIZ = Path(__file__).resolve().parents[1]
K, SC, ETP, N = 0.2, 100.0, 2.0, 10
P = np.zeros(N); P[0] = 50.0

sim = simular_m1(P, np.full(N, ETP), k=K, Sc=SC, S0=0.0)

wb = Workbook(); ws = wb.active; ws.title = "traza_M1"
ws["A1"], ws["B1"] = "k (1/dia)", K
ws["A2"], ws["B2"] = "Sc (mm)", SC
ws["A3"], ws["B3"] = "S0 (mm)", 0.0
enc = ["dia", "P", "ETp", "W = S_ant + P", "E = min(W, ETp*min(1, W/Sc))", "q = k*(W-E)", "S = W-E-q",
       "E python", "q python", "S python", "max |Excel - python|", "residuo P-E-q-dS"]
for j, t in enumerate(enc, 1):
    ws.cell(5, j, t).font = Font(bold=True)
for i in range(N):
    f = 6 + i
    s_ant = "$B$3" if i == 0 else f"G{f-1}"
    ws.cell(f, 1, i + 1)
    ws.cell(f, 2, float(P[i]))
    ws.cell(f, 3, ETP)
    ws.cell(f, 4, f"={s_ant}+B{f}")
    ws.cell(f, 5, f"=MIN(D{f},C{f}*MIN(1,D{f}/$B$2))")
    ws.cell(f, 6, f"=$B$1*(D{f}-E{f})")
    ws.cell(f, 7, f"=D{f}-E{f}-F{f}")
    ws.cell(f, 8, float(sim.E.iloc[i]))
    ws.cell(f, 9, float(sim.q.iloc[i]))
    ws.cell(f, 10, float(sim.S.iloc[i]))
    ws.cell(f, 11, f"=MAX(ABS(E{f}-H{f}),ABS(F{f}-I{f}),ABS(G{f}-J{f}))")
    ws.cell(f, 12, f"=B{f}-E{f}-F{f}-(G{f}-{s_ant})")
ws.column_dimensions["E"].width = 28
salida = RAIZ / "auditoria" / "traza_m1_tormenta.xlsx"
wb.save(salida)
print(sim.round(3).to_string())
print("->", salida.relative_to(RAIZ))

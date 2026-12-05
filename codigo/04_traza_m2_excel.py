"""Traza a mano de M2 en Excel (3A.5): dos dias seguidos, uno con lluvia y uno seco.

Cada fila es una variable y cada dia una columna: la columna C (dia 1) y D (dia 2) recalculan con formulas de Excel,
E y F traen lo que da simular_m2 y G la mayor diferencia. Abajo, el residuo de masa de cada tanque.
Salida: auditoria/traza_m2_dos_dias.xlsx        Uso: python codigo/04_traza_m2_excel.py
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

from modelo_m2 import simular_m2

RAIZ = Path(__file__).resolve().parents[1]
PAR = {"FC": 200.0, "beta": 2.0, "LP": 0.7, "PERC": 2.0, "k1": 0.2, "k2": 0.02}
INI = {"SM0": 100.0, "U0": 5.0, "L0": 50.0}
P, ETP = [30.0, 0.0], [3.0, 4.0]

sim = simular_m2(P, ETP, PAR, **INI)

wb = Workbook(); ws = wb.active; ws.title = "traza_M2"
for i, (k, v) in enumerate(list(PAR.items()) + list(INI.items()), 1):     # parametros en A1:B9
    ws.cell(i, 1, k); ws.cell(i, 2, v)
n = {k: f"$B${i}" for i, k in enumerate(list(PAR) + list(INI), 1)}

# variable, formula del dia (c = columna del dia, a = columna del dia anterior o None), columna en sim
filas = [
    ("SM ini", lambda c, a: f"={n['SM0']}" if a is None else f"={a}{{SM}}", "SM_ini"),
    ("U ini", lambda c, a: f"={n['U0']}" if a is None else f"={a}{{U}}", "U_ini"),
    ("L ini", lambda c, a: f"={n['L0']}" if a is None else f"={a}{{L}}", "L_ini"),
    ("P", None, "P"), ("ETp", None, "ETp"),
    ("R = P (SM/FC)^beta", lambda c, a: f"={c}{{P}}*({c}{{SM ini}}/{n['FC']})^{n['beta']}", "R"),
    ("W = SM + P - R", lambda c, a: f"={c}{{SM ini}}+{c}{{P}}-{c}{{R}}", None),
    ("X = max(0, W - FC)", lambda c, a: f"=MAX(0,{c}{{W}}-{n['FC']})", "X"),
    ("W = min(W, FC)", lambda c, a: f"=MIN({c}{{W}},{n['FC']})", None),
    ("E = min[W, ETp min(1, W/(LP FC))]",
     lambda c, a: f"=MIN({c}{{Wc}},{c}{{ETp}}*MIN(1,{c}{{Wc}}/({n['LP']}*{n['FC']})))", "E"),
    ("SM = W - E", lambda c, a: f"={c}{{Wc}}-{c}{{E}}", "SM"),
    ("U* = U + R + X", lambda c, a: f"={c}{{U ini}}+{c}{{R}}+{c}{{X}}", None),
    ("D = min(PERC, U*)", lambda c, a: f"=MIN({n['PERC']},{c}{{U*}})", "D"),
    ("qr = k1 (U* - D)", lambda c, a: f"={n['k1']}*({c}{{U*}}-{c}{{D}})", "qr"),
    ("U = U* - D - qr", lambda c, a: f"={c}{{U*}}-{c}{{D}}-{c}{{qr}}", "U"),
    ("L* = L + D", lambda c, a: f"={c}{{L ini}}+{c}{{D}}", None),
    ("qb = k2 L*", lambda c, a: f"={n['k2']}*{c}{{L*}}", "qb"),
    ("L = L* - qb", lambda c, a: f"={c}{{L*}}-{c}{{qb}}", "L"),
    ("q = qr + qb", lambda c, a: f"={c}{{qr}}+{c}{{qb}}", "q"),
    ("residuo suelo P-R-X-E-dSM", lambda c, a: f"={c}{{P}}-{c}{{R}}-{c}{{X}}-{c}{{E}}-({c}{{SM}}-{c}{{SM ini}})", None),
    ("residuo rapido R+X-D-qr-dU", lambda c, a: f"={c}{{R}}+{c}{{X}}-{c}{{D}}-{c}{{qr}}-({c}{{U}}-{c}{{U ini}})", None),
    ("residuo lento D-qb-dL", lambda c, a: f"={c}{{D}}-{c}{{qb}}-({c}{{L}}-{c}{{L ini}})", None),
]
F0 = 12
clave = {"SM": "SM = W - E", "U": "U = U* - D - qr", "L": "L = L* - qb", "W": "W = SM + P - R",
         "Wc": "W = min(W, FC)", "U*": "U* = U + R + X", "L*": "L* = L + D"}
fila_de = {nom: F0 + 1 + i for i, (nom, _, _) in enumerate(filas)}
for nom in filas:
    fila_de.setdefault(nom[0].split(" =")[0], fila_de[nom[0]])
for k, v in clave.items():
    fila_de[k] = fila_de[v]

for j, t in enumerate(["variable (mm)", "", "dia 1 Excel", "dia 2 Excel", "dia 1 python", "dia 2 python",
                       "max |Excel - python|"], 1):
    ws.cell(F0, j, t).font = Font(bold=True)
for i, (nom, f, col) in enumerate(filas):
    r = F0 + 1 + i
    ws.cell(r, 1, nom)
    for d, (c, a) in enumerate([("C", None), ("D", "C")]):
        if f is None:
            ws.cell(r, 3 + d, float(sim[col].iloc[d]))
        else:
            txt = f(c, a)
            for k in sorted(fila_de, key=len, reverse=True):
                txt = txt.replace("{" + k + "}", str(fila_de[k]))
            ws.cell(r, 3 + d, txt)
        if col is not None:
            ws.cell(r, 5 + d, float(sim[col].iloc[d]))
    if col is not None:
        ws.cell(r, 7, f"=MAX(ABS(C{r}-E{r}),ABS(D{r}-F{r}))")
ws.column_dimensions["A"].width = 36
for c in "CDEFG":
    ws.column_dimensions[c].width = 14

salida = RAIZ / "auditoria" / "traza_m2_dos_dias.xlsx"
wb.save(salida)
print(sim.T.round(4).to_string())
print("->", salida.relative_to(RAIZ))

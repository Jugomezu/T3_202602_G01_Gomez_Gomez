"""Hoja para verificar a mano el efecto de cada control de M1 (3A.3): tormenta del Lab 1 y 4 cambios, uno a la vez.

Cada hoja tiene los parametros en celdas (B2:B5) y las ecuaciones de 3.1 como formulas de Excel, dia por dia.
Python NO calcula nada aqui: la hoja se recalcula al abrirla, para que la verificacion sea del equipo.
La hoja "resumen" compara el pico de q, la descarga total, la ET total y S al final de cada caso.

Salida: auditoria/traza_m1_controles.xlsx        Uso: python codigo/15_traza_m1_controles_excel.py
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

RAIZ = Path(__file__).resolve().parents[1]
N_DIAS = 15
LLUVIA_DIA1_MM = 50.0

# caso base del Lab 1 y los 4 cambios de 3A.3 (cada uno cambia UN solo control)
CASOS = {
    "base":         {"k": 0.2, "Sc": 100.0, "ETp": 2.0, "S0": 0.0},
    "1_k_0.4":      {"k": 0.4, "Sc": 100.0, "ETp": 2.0, "S0": 0.0},
    "2_Sc_20":      {"k": 0.2, "Sc": 20.0,  "ETp": 2.0, "S0": 0.0},
    "3_ETp_6":      {"k": 0.2, "Sc": 100.0, "ETp": 6.0, "S0": 0.0},
    "4_S0_100":     {"k": 0.2, "Sc": 100.0, "ETp": 2.0, "S0": 100.0},
}

libro = Workbook()
libro.remove(libro.active)
negrita = Font(bold=True)
FILA_1 = 8                     # primera fila de dias
fila_fin = FILA_1 + N_DIAS - 1

for nombre, par in CASOS.items():
    hoja = libro.create_sheet(nombre)
    for fila, (clave, unidad) in enumerate([("k", "1/dia"), ("Sc", "mm"), ("ETp", "mm/dia"), ("S0", "mm")], start=2):
        hoja.cell(fila, 1, clave).font = negrita
        hoja.cell(fila, 2, par[clave])
        hoja.cell(fila, 3, unidad)
    encabezado = ["dia", "P", "S_ini", "W = S_ini + P", "E = min[W, ETp*min(1, W/Sc)]", "q = k*(W - E)",
                  "S = W - E - q", "residuo P - E - q - (S - S_ini)"]
    for col, texto in enumerate(encabezado, start=1):
        hoja.cell(FILA_1 - 1, col, texto).font = negrita
    for i in range(N_DIAS):
        f = FILA_1 + i
        hoja.cell(f, 1, i + 1)
        hoja.cell(f, 2, LLUVIA_DIA1_MM if i == 0 else 0.0)                       # P: tormenta el dia 1
        hoja.cell(f, 3, "=$B$5" if i == 0 else f"=G{f - 1}")                     # S_ini = S0 o S del dia anterior
        hoja.cell(f, 4, f"=C{f}+B{f}")                                            # W = S(t-1) + P
        hoja.cell(f, 5, f"=MIN(D{f},$B$4*MIN(1,D{f}/$B$3))")                     # E = min[W, ETp min(1, W/Sc)]
        hoja.cell(f, 6, f"=$B$2*(D{f}-E{f})")                                     # q = k (W - E)
        hoja.cell(f, 7, f"=D{f}-E{f}-F{f}")                                       # S = W - E - q
        hoja.cell(f, 8, f"=B{f}-E{f}-F{f}-(G{f}-C{f})")                           # residuo (debe ser 0)
    hoja.column_dimensions["E"].width = 30
    hoja.column_dimensions["H"].width = 30

resumen = libro.create_sheet("resumen", 0)
cols = ["caso", "pico de q (mm/dia)", "q dia 5 (mm/dia)", "q total (mm)", "E total (mm)", "S al final (mm)",
        "P + S0 - E - q - S_final (cierre)"]
for col, texto in enumerate(cols, start=1):
    resumen.cell(1, col, texto).font = negrita
for fila, nombre in enumerate(CASOS, start=2):
    h = f"'{nombre}'!"
    resumen.cell(fila, 1, nombre)
    resumen.cell(fila, 2, f"=MAX({h}F{FILA_1}:F{fila_fin})")
    resumen.cell(fila, 3, f"={h}F{FILA_1 + 4}")
    resumen.cell(fila, 4, f"=SUM({h}F{FILA_1}:F{fila_fin})")
    resumen.cell(fila, 5, f"=SUM({h}E{FILA_1}:E{fila_fin})")
    resumen.cell(fila, 6, f"={h}G{fila_fin}")
    resumen.cell(fila, 7, f"=SUM({h}B{FILA_1}:B{fila_fin})+{h}B5-SUM({h}E{FILA_1}:E{fila_fin})"
                          f"-SUM({h}F{FILA_1}:F{fila_fin})-{h}G{fila_fin}")
resumen.cell(8, 1, "Cada hoja cambia un solo control respecto a 'base'. Las cifras se calculan al abrir el archivo.")
resumen.column_dimensions["A"].width = 14

salida = RAIZ / "auditoria/traza_m1_controles.xlsx"
libro.save(salida)
print("->", salida)

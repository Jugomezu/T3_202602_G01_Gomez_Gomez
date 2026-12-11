# 3A.5: traza a mano de dos dias consecutivos de HBV (Juan)

Calculada a mano por Juan (calculadora), enviada el 2026-12-07, 4:19 p. m. (hora de Colombia). Valores tal cual.

Parametros: FC = 200 mm, beta = 2, LP = 0.7, PERC = 2 mm/dia, k1 = 0.2, k2 = 0.02.
Estado inicial: SM = 100, U = 5, L = 50 mm. Dia 1: P = 30, ETp = 3 mm. Dia 2: P = 0, ETp = 4 mm.
Ecuaciones en el orden de `codigo/modelo_m2.py` (seccion 3.2 del enunciado).

| Variable (mm) | Dia 1 | Dia 2 |
|---|---|---|
| R | 7.5 | 0 |
| X | 0 | 0 |
| E | 2.625 | 3.425 |
| SM | 119.875 | 116.45 |
| D | 2 | 2 |
| qr | 2.1 | 1.28 |
| U | 8.4 | 5.12 |
| qb | 1.04 | 1.0592 |
| L | 50.96 | 51.9008 |
| q | 3.14 | 2.3392 |

Contraste: `simular_m2` (rama de M2) y `auditoria/traza_m2_dos_dias.xlsx` dan los mismos 20 valores (diferencia 0 al
redondeo mostrado).

Balance de los dos dias (cuenca completa): P - E - q = 30 - 6.05 - 5.4792 = 18.4708 mm;
dSM + dU + dL = 16.45 + 0.12 + 1.9008 = 18.4708 mm. Cierra. Por tanque, U: (R + X) - (D + qr) = 7.5 - 7.38 = 0.12 = dU.
Juan dijo primero que no cerraba (4:19 p. m.); Claude le explico que R, X y D son flujos internos y que los cambios van
contra el estado inicial. Explicacion de Juan (4:24 p. m., texto tal cual):
"El balance cierra porque la suma de las diferencias de los almacenamientos es igual a P-E-q, o sea, que lo que entra y
no sale (P-E-q) es igual a lo que cambian los almacenamientos, y es porque este excedente se almacenó en los "tanques"

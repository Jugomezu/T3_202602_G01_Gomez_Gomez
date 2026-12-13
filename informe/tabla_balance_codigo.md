# Ecuaciones de balance por compartimento y donde se implementan (3A, esquema de compartimentos)

Lineas segun la rama de M2 (`claude/project-thread-z3crla`, commit db4bbb3); hay que revisarlas si el codigo cambia.
Los esquemas estan en `figuras/esquema_m1`, `figuras/esquema_m2` y `figuras/esquema_m2_nash` (scripts 16 y 21).
Todo en mm/dia. "Comprobacion independiente" es donde se recalcula el balance con las series guardadas
(`codigo/balance.py`, `residuo_diario`, tolerancia 1e-9 mm/dia), fuera de la funcion de paso.

## M1, embalse lineal (`codigo/modelo_m1.py`, `paso_m1`)

| Compartimento | Ecuacion de balance | Instruccion que la implementa | Comprobacion independiente |
|---|---|---|---|
| S (tanque unico) | S(t) = S(t-1) + P - E - q | l. 24 `W = S + P`; l. 25 `E = min(W, ETp * min(1.0, W / Sc))`; l. 26 `q = k * (W - E)`; l. 27 `S_nuevo = W - E - q` | `pruebas/test_m1.py` l. 40; `07_corrida_m1_prueba.py` l. 24 |

## M2, HBV simplificado (`codigo/modelo_m2.py`, `paso_m2`)

| Compartimento | Ecuacion de balance | Instruccion que la implementa | Comprobacion independiente |
|---|---|---|---|
| SM (suelo) | SM(t) = SM(t-1) + P - R - X - E | l. 44 `R = P * (SM / FC) ** beta`; l. 45 `W = SM + P - R`; l. 46 `X = max(0.0, W - FC)`; l. 47 `W = W - X`; l. 48 `E = min(W, ETp * min(1.0, W / (LP * FC)))`; l. 49 `SM_n = W - E` | `pruebas/test_m2.py` l. 19; `08_corrida_m2_prueba.py` l. 32 |
| U (rapido) | U(t) = U(t-1) + R + X - D - qr | l. 50 `U_ast = U + R + X`; l. 51 `D = min(PERC, U_ast)`; l. 52 `qr = k1 * (U_ast - D)`; l. 53 `U_n = U_ast - D - qr` | `pruebas/test_m2.py` l. 20; `08_corrida_m2_prueba.py` l. 33 |
| L (lento) | L(t) = L(t-1) + D - qb | l. 54 `L_ast = L + D`; l. 55 `qb = k2 * L_ast`; l. 56 `L_n = L_ast - qb` | `pruebas/test_m2.py` l. 21; `08_corrida_m2_prueba.py` l. 34 |
| Total | (SM+U+L)(t) - (SM+U+L)(t-1) = P - E - q, con q = qr + qb | suma de las tres filas (R, X y D son transferencias internas y se cancelan) | `pruebas/test_m2.py` l. 22; `13_calibrar_m2.py` l. 126 |

Nota: `max(0.0, W - FC)` (l. 46) no es un recorte silencioso: es la definicion del exceso X del enunciado, y el agua
que sale de SM entra completa a U (l. 50). Lo mismo con `min(PERC, U_ast)` y `min(W, ...)`: limitan un flujo a lo que hay,
no corrigen un estado.

## M2 con cascada de Nash (`codigo/nash.py`, `transitar` y `simular_m2_nash`)

| Compartimento | Ecuacion de balance | Instruccion que la implementa | Comprobacion independiente |
|---|---|---|---|
| T (agua en transito en la cascada) | T(t) = T(t-1) + qr - qr_transitado | l. 41 `salida = np.convolve(qr, w)[: len(qr)]`; l. 42 `transito = np.convolve(qr, 1.0 - np.cumsum(w))[: len(qr)]`; l. 51 `T_ini` | `pruebas/test_nash.py` l. 49; `09_nash_prueba.py` l. 31 |
| Total | (SM+U+L+T)(t) - (SM+U+L+T)(t-1) = P - E - q_t, con q_t = qr_transitado + qb | l. 52 `sim["q_t"] = sim.qr_t + sim.qb` | `pruebas/test_nash.py` l. 51; `18_calibrar_m2_nash.py` l. 78 |

La cascada no se escribe tanque por tanque: se usa su respuesta equivalente (pesos w_j de la distribucion gamma,
`pesos_nash`), que da el mismo caudal que n tanques lineales iguales en serie. Por eso T es el agua de toda la cascada,
no la de cada tanque.

## M4a y M4b, semidistribuido (`codigo/36_modelos_m4a_m4b.py`)

| Compartimento | Ecuacion de balance | Instruccion que la implementa | Comprobacion independiente |
|---|---|---|---|
| SM_i, U_i, L_i (cada unidad) | las mismas de M2, unidad por unidad | l. 133 `dia = paso_m2(sm, u, l, ...)`; l. 140 actualiza estados | l. 157 `residuo_diario` por unidad con `assert`; `pruebas/test_m4.py` |
| T_i (Nash por unidad) | T_i(t) = T_i(t-1) + qr_i - qr_t,i | `transitar(df["qr"].values, w)` | l. 157 (incluye T en S) |
| Total en San Gil | sum_i (A_i/A)(S_i(t) - S_i(t-1)) = P - E - q | l. 177 `acum[col] += peso * df_u[col]` (flujos y estados) | l. 185 `residuo_diario` agregado; `resultados/m4/comparacion_m2_m4a_m4b.csv` (residuo max < 4e-13 mm) |

Como los pesos suman 1 y la suma es lineal, el balance agregado cierra si cierra cada unidad.


# 3A.5: proceso fisico, ecuacion, variable, archivo y unidades (M1 y M2)

Tabla armada por Claude leyendo `codigo/modelo_m1.py`, `codigo/modelo_m2.py` y `codigo/nash.py`; revisada y aprobada por
Juan (2026-12-11, 6:19 p. m.: "Bacaniimo está"). M4 (reuso del paso por unidad y ponderacion por area) lo completa
Andrea Gomez Mahecha.

Todas las laminas en mm (flujos en mm/dia); paso diario; las ecuaciones se aplican en el orden de la tabla.

## M1: embalse lineal (seccion 3.1) — `codigo/modelo_m1.py`, funcion `paso_m1`

| # | Proceso fisico | Ecuacion | Variable en el codigo | Unidad |
|---|---|---|---|---|
| 1 | Entra la lluvia al tanque | W = S(t-1) + P | `W`, `S`, `P` | mm |
| 2 | ET real limitada por el agua y por la humedad (umbral Sc) | E = min[W, ETp min(1, W/Sc)] | `E`, `ETp`, `Sc` | mm/dia; Sc en mm |
| 3 | Descarga lineal: fraccion k de lo que queda | q = k (W - E) | `q`, `k` | mm/dia; k en 1/dia |
| 4 | Almacenamiento al final del dia | S(t) = W - E - q | `S_nuevo` | mm |
| -- | Balance revisado aparte | P - E - q - (S_fin - S_ini) = 0 (tol 1e-9) | `balance.residuo_diario` (`codigo/balance.py`) | mm/dia |

## M2: HBV simplificado sin nieve (seccion 3.2) — `codigo/modelo_m2.py`, funcion `paso_m2`

| # | Proceso fisico | Ecuacion | Variable en el codigo | Unidad |
|---|---|---|---|---|
| 1 | Recarga no lineal: parte de la lluvia que el suelo no retiene | R = P (SM/FC)^beta | `R`, `SM`, `FC`, `beta` | mm/dia; FC en mm; beta adim. |
| 2 | Agua en el suelo antes de la ET | W = SM + P - R | `W` | mm |
| 3 | Exceso por saturacion (suelo lleno) | X = max(0, W - FC); W = min(W, FC) | `X` | mm/dia |
| 4 | ET real limitada por humedad del suelo (umbral LP FC) | E = min[W, ETp min(1, W/(LP FC))] | `E`, `LP` | mm/dia; LP adim. |
| 5 | Humedad del suelo al final del dia | SM' = W - E | `SM_n` | mm |
| 6 | Tanque rapido recibe recarga y exceso | U* = U + R + X | `U_ast` | mm |
| 7 | Percolacion de la zona alta a la baja | D = min(PERC, U*) | `D`, `PERC` | mm/dia |
| 8 | Flujo rapido (subsuperficial) | qr = k1 (U* - D); U' = U* - D - qr | `qr`, `k1`, `U_n` | mm/dia; k1 en 1/dia |
| 9 | Flujo base desde el tanque lento | L* = L + D; qb = k2 L*; L' = L* - qb | `qb`, `k2`, `L_n` | mm/dia; k2 en 1/dia (k2 < k1) |
| 10 | Caudal total | q = qr + qb | `q` | mm/dia |
| -- | Balance por tanque, revisado aparte | SM: P - R - X - E = dSM; U: R + X - D - qr = dU; L: D - qb = dL | `codigo/balance.py`, `codigo/pruebas/test_m2.py` | mm/dia |

## Cascada de Nash sobre qr (seccion 4.1) — `codigo/nash.py`, funcion `pesos_nash`

| Proceso fisico | Ecuacion | Variable en el codigo | Unidad |
|---|---|---|---|
| Transito del flujo rapido por n embalses lineales iguales | w_j = F(j+1) - F(j), F = gamma acumulada (forma n, escala k) | `pesos_nash(n, k)` | n adim.; k en dias |
| Retardo medio del pulso | n k | -- | dias |
| Agua en transito (balance) | qr(t) - qr_transitado(t) = T(t) - T(t-1) | `T` | mm |

## M4a y M4b: HBV semidistribuido (seccion 3.4) — `codigo/36_modelos_m4a_m4b.py` y `38_m4b_calibracion_y_act4.py`

Hecho por Andrea Gomez Mahecha; filas agregadas al unir su rama (13 dic). Cada unidad i (6 unidades disjuntas,
`datos/tarea1/shp/unidades_fonce.geojson`) usa las ecuaciones 1-10 de M2 sin cambios.

| # | Proceso fisico | Ecuacion | Variable en el codigo | Unidad |
|---|---|---|---|---|
| 1 | Forzantes propias de cada unidad | P_i(t), ETp_i(t) | `p_mm`, `etp_mm` (`34_forzantes_unidades_fonce.py`) | mm/dia |
| 2 | Mismo paso de M2 en cada unidad | ecuaciones 1-10 de M2 con estados SM_i, U_i, L_i | `paso_m2` en `correr_unidad_con_paso_m2` | mm |
| 3 | Caudal en San Gil = suma ponderada por area | q(t) = sum_i (A_i/A) q_i(t) | `acum[col] += peso * df_u[col]`, `peso` = A_i/A | mm/dia |
| 4 | M4a: parametros iguales en todas las unidades | theta_i = theta_M2 | `leer_parametros_m2` | -- |
| 5 | M4b: capacidad de campo desde el suelo | FC_i = lambda AWC_200cm,i | `FC_awc200cm_mm`, `lambda_opt_V1` | mm; lambda adim. |
| 6 | M4b: umbral de ET segun cobertura | LP_i = sum_c f_c,i LP_c (MapBiomas 2022) | `LP_POR_CLASE`, `LP_m4b` | adim. |
| 7 | Nash (opcional) en cada unidad sobre qr_i | igual que M2 con Nash | `transitar` | mm/dia |
| -- | Balance por unidad y agregado | P_i - E_i - q_i = dS_i; y lo mismo con las sumas ponderadas | `residuo_diario` l. 157 y l. 185 | mm/dia |


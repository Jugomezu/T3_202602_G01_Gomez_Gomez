# 3A.5: proceso fisico, ecuacion, variable, archivo y unidades (M1 y M2)

> \borradorIA: tabla armada por Claude leyendo `codigo/modelo_m1.py` (rama de M1) y `codigo/modelo_m2.py` y
> `codigo/nash.py` (rama de M2). Pendiente de revision de Juan. M4 (reuso del paso por unidad y ponderacion por area)
> lo completa Andrea Gomez Mahecha.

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

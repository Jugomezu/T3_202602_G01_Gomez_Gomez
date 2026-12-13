# 3A.1 Arquitectura del programa

Referencias a la rama de M2 (`claude/project-thread-z3crla`, commit db4bbb3). El enunciado pide cuatro piezas separadas
y cuatro reglas; abajo, donde esta cada una y como se comprueba.

## Las cuatro piezas

| Pieza | M1 | M2 | M2 con Nash | M4a / M4b (Andrea Gomez Mahecha) | Que hace |
|---|---|---|---|---|---|
| Paso de un dia | `modelo_m1.py`, `paso_m1(S, P, ETp, k, Sc)` | `modelo_m2.py`, `paso_m2(SM, U, L, P, ETp, FC, beta, LP, PERC, k1, k2)` | igual que M2 | el mismo `paso_m2` de M2, sin copiarlo (`36_modelos_m4a_m4b.py` l. 133) | Recibe los estados del dia anterior, la lluvia y la ETp de un dia y los parametros; devuelve estados y flujos del dia. Nada mas. |
| Ciclo en el tiempo | `simular_m1(P, ETp, k, Sc, S0)` | `simular_m2(P, ETp, par, SM0, U0, L0)` | `nash.py`, `simular_m2_nash(...)`: corre `simular_m2` y despues transita qr (`transitar`) | `correr_unidad_con_paso_m2` (l. 127): ciclo dia a dia por unidad; `correr_semidistribuido` (l. 163): corre las 6 unidades y suma flujos y estados con el peso de area A_i/A (l. 177) | `for` dia por dia que llama al paso y guarda todo. |
| Optimizador | `10_calibrar_m1.py` | `13_calibrar_m2.py` | `18_calibrar_m2_nash.py` | M4a no se recalibra (usa los parametros de M2); M4b solo calibra lambda con `minimize_scalar` acotado (`38_m4b_calibracion_y_act4.py` l. 85), que llama al mismo `correr_semidistribuido` | `differential_evolution` (scipy) propone parametros, llama al simulador y evalua la metrica solo en los dias de calibracion. |
| Visualizacion y diagnostico | `17_diagnostico_m2_v1.py`, scripts 16 y 21 (esquemas), generador del documento de trabajo | | | scripts 37 y 39 (almacenamientos y firmas de F8) leen las series guardadas en `resultados/m4/` | Leen las series guardadas en `resultados/`; no corren el modelo por su cuenta. |

Funciones de apoyo compartidas: `forzantes.py` (P, ETp y q observado), `metricas.py` (NSE, KGE, log-NSE, PBIAS) y
`balance.py` (residuo de masa, aparte del modelo).

## Las cuatro reglas

1. **El paso de un dia no lee caudales observados.** `paso_m1` y `paso_m2` solo reciben estados, P, ETp y parametros:
   no tienen ningun argumento de caudal. `simular_m1` y `simular_m2` tampoco. El caudal observado solo existe en
   `forzantes.q_obs_mm()` y lo usan los optimizadores y las metricas. Los estados iniciales no salen de Q: S0 = 0 en M1,
   SM0 = FC/2, U0 = L0 = 0 en M2 (`13_calibrar_m2.py`, `iniciales`), mas un ano de calentamiento (1998).
   Prueba de auditoria (3B.3): correr con Q observado reemplazado por huecos o permutado y verificar que la simulacion
   sale identica.
2. **El optimizador llama al mismo simulador que la validacion.** En cada script de calibracion la funcion objetivo
   llama a `simular_m1` / `simular_m2` / `simular_m2_nash`, y con los parametros optimos se vuelve a llamar la misma
   funcion para calcular las metricas de calibracion y de validacion (por ejemplo `13_calibrar_m2.py`, l. 109 y l. 124).
   Prueba de auditoria: recalcular la metrica de calibracion desde la serie guardada y obtener el mismo valor.
3. **Estados y flujos no se esconden.** `simular_m2` devuelve un DataFrame con, para cada dia, SM_ini, U_ini, L_ini,
   P, ETp, R, X, E, D, qr, qb, q y los estados finales; `simular_m1` devuelve S_ini, P, ETp, E, q y S. Se guardan en
   `resultados/m1/m1_v1_diaria.csv` y `resultados/m2/m2_*_diaria.csv`.
4. **El balance de masa se revisa aparte.** El paso no calcula su propio residuo; `balance.py` (`residuo_diario`) lo
   recalcula con las series guardadas, por compartimento y en total, con tolerancia explicita (1e-9 mm/dia). Ver
   `informe/tabla_balance_codigo.md`.

## M4a y M4b contra las cuatro reglas (revisado al unir, 13 dic)

1. Sin caudal observado: `paso_m2` y `correr_semidistribuido` solo reciben P_i, ETp_i y parametros. Estados iniciales
   SM = U = L = 0 en cada unidad (l. 130), con el mismo ano de calentamiento 1998; M2 arranca en SM0 = FC/2, pero el
   calentamiento borra la diferencia (las metricas de M2 que salen del script 36 son las de la calibracion oficial).
2. Mismo simulador: la funcion objetivo de lambda y la validacion llaman a `correr_semidistribuido`.
3. Estados guardados: `resultados/m4/series_unidades_m4a_m4b.csv` (por unidad) y `series_agregadas_m2_m4a_m4b.csv`.
4. Balance aparte: `residuo_diario` por unidad (l. 157) y agregado (l. 185), con `assert`. Prueba: con 6 unidades
   identicas M4a reproduce M2 y M2 con Nash con error < 1e-12 mm (`pruebas/test_m4.py`).

## Que no aplica

Sacramento (3A.1 lo menciona) es del modulo A; si el equipo no escoge el modulo A, esta parte no aplica.

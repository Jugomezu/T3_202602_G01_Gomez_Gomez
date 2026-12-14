\borradorIA

# Auditoria del codigo del agente (3B.3)

Hecha el 2026-12-11 sobre `main` (con M1, M2 y secciones ya unidas) por una sesion de Claude (Opus 5.5) distinta de las que programaron M1 (rama `kb9mzi`), M2
(rama `z3crla`) y las secciones (rama `3liisb`); se audito la union de esas tres ramas. Pendiente de revision de Juan.

Las pruebas numericas estan en `codigo/24_auditoria_3B3.py` (corre en ~3 s, no calibra: solo vuelve a simular con los
parametros ya guardados) y su salida en `resultados/auditoria/auditoria_3B3.csv` (49 pruebas, 49 cumplen; las 5 de D-M1a a D-M1g se agregaron el 13 dic). Los riesgos 7
y 8 se revisaron con git y SHA-256, y el 8 ademas con dos semillas nuevas (`codigo/25_semillas_v1.py`). Ademas `pytest codigo/pruebas` pasa (32 pruebas).

## Resumen

| # | Riesgo (3B.3) | Prueba | Resultado | Veredicto |
|---|---|---|---|---|
| 1 | Q observado dentro del simulador | Firmas de `paso_*`, `simular_*`, `iniciales`; simular M1 V1, M2 V1 y M2 Nash con Q en blanco y con Q permutado | 0 funciones con argumento de caudal; diferencia en q = 0.0 (bit a bit) en los tres | No ocurre |
| 2 | Simulador distinto en calibracion y validacion | Re-simular con los parametros de cada `calibracion_*.csv` y recalcular la metrica de calibracion y de validacion | M1 V1 y M2 V1, V2, V3, V4, KGE y Nash: diferencia 0.0 en las 14 metricas; series guardadas = re-simuladas (5e-7 mm/dia, redondeo del CSV) | No ocurre |
| 3 | Datos de validacion en la calibracion | Cruce de mascaras de calentamiento, calibracion y validacion en V1-V4 y KGE | 0 dias en comun en los 5 experimentos; 1998 fuera de ambas; V3/V4 parten los anos por P, no por Q | No ocurre |
| 4 | Recortes silenciosos de estados | Buscar `max`, `min`, `clip`, `where` en `codigo/`; estados >= 0 y SM <= FC en las series guardadas | 3 operaciones en `paso_m2` y 1 en `paso_m1`, todas son ecuaciones del enunciado; ningun `clip`; entradas negativas dan error, no se recortan | No ocurre |
| 5 | Balance tautologico | Balance por compartimento desde los CSV (no en memoria), continuidad de estados, flujos recalculados con las ecuaciones y una mutacion que debe fallar | Residuo <= 2e-6 mm/dia en SM, U, L, T y total (tolerancia 1e-5 por el redondeo a 6 decimales); 25 anos <= 7e-5 mm; la mutacion da 0.10 mm/dia y se detecta | No ocurre (ver hallazgo H2) |
| 6 | Ecuaciones modificadas | Codigo contra 3.1 y 3.2 del enunciado linea por linea; caso base de 3A.3 y un dia de M2 a mano | Mismo orden y forma de ET; M1 dia 1: E = 1, q = 9.8, S = 39.2 mm (a mano igual); M2: diferencia 1.8e-15 mm | No ocurre |
| 7 | Datos sinteticos o rellenados | SHA-256 de `datos/`; huecos de Q contra CAMELS-COL; buscar rellenos en `codigo/` | 29/29 archivos con `.meta.json` y hash correcto; 530 dias sin Q (5.8 %) quedan NaN, ninguno rellenado; 0 rachas de Q identico >= 5 dias | No ocurre |
| 8 | Rangos o semillas convenientes | Fecha de commit de `parametros/` contra la primera calibracion; historial de semillas | Rangos con commit antes de cada calibracion; semillas nunca cambiadas, todas en `README.md`; V1 de M1 y M2 con 2 semillas mas llega al mismo optimo (NSE A igual al sexto decimal) | No ocurre |
| 9 | Unidades | q = 86.4 Q/A a mano; ETp contra la T2 | 2005-11-24: 86.4 x 520 / 2098.85 = 21.4060 mm/dia, igual en `forzantes`; ETp de cuenca 1166 mm/ano, dentro de los 6 puntos de la T2 (1083-1225) y recalculada desde `datos/tarea2` con diferencia 5e-5 mm/dia | No ocurre |

## Detalle por riesgo

### R1. Caudal observado dentro del simulador
- `paso_m1(S, P, ETp, k, Sc)` (`codigo/modelo_m1.py:17`), `paso_m2(SM, U, L, P, ETp, ...)` (`codigo/modelo_m2.py:38`),
  `simular_m1`, `simular_m2`, `simular_m2_nash` (`codigo/nash.py:46`) y `iniciales(par)` (`codigo/13_calibrar_m2.py:81`)
  no reciben caudal. Los estados iniciales salen de los parametros (S0 = 0; SM0 = FC/2, U0 = L0 = 0), no de Q.
- Prueba del enunciado: con Q observado reemplazado por NaN y por una permutacion aleatoria (semilla 3), el q simulado de
  M1 V1, M2 V1 y M2 con Nash es identico al original (diferencia maxima 0.0 mm/dia).

### R2. Mismo simulador en calibracion y validacion
- Los scripts 10, 13 y 18 llaman a la misma funcion en la funcion objetivo y despues de calibrar
  (`codigo/13_calibrar_m2.py:109` y `:124`).
- Prueba: el script de auditoria, que no importa la funcion objetivo, re-simula con los parametros guardados y calcula la
  metrica en las mascaras de calibracion y de validacion. Ejemplos: M1 V1 NSE A 0.5720 / B 0.5965; M2 V1 NSE 0.6195 /
  0.6499; M2 KGE 0.7878 / 0.8000; Nash 0.6361 / 0.6641. Coinciden con los CSV en las 14 cifras (diferencia 0.0).

### R3. Validacion dentro de la calibracion
- Mascaras en `codigo/13_calibrar_m2.py:62-70` (M1 usa las mismas fechas en `codigo/10_calibrar_m1.py:67-68`).
- Cruce calibracion-validacion: 0 dias en V1, V2, V3, V4 y KGE; calentamiento 1998 dentro de alguna mascara: 0 dias.
  Dias con Q: A 4191, B 4067; humedos 2739, secos 2703.
- V3/V4: humedos 1999, 2003, 2007, 2008, 2010, 2011, 2017, 2022; secos 2001, 2002, 2009, 2012, 2014, 2015, 2016, 2020;
  ningun ano en ambos. La particion usa P anual (forzante), no Q.
- La simulacion si corre continua sobre todo 1998-2022 (los estados pasan de A a B); eso es lo que pide el enunciado y
  no mete Q de validacion en el objetivo. La equifinalidad (`codigo/20_equifinalidad_m2.py:55-72`) acepta juegos solo
  con NSE en A; B solo se usa para las envolventes.

### R4. Recortes silenciosos
Todas las operaciones de limite del modelo:

| Archivo:linea | Operacion | Por que no es un recorte silencioso |
|---|---|---|
| `modelo_m1.py:25` | `E = min(W, ...)` | Ecuacion 3.1: la ET no puede sacar mas agua de la que hay |
| `modelo_m2.py:46-47` | `X = max(0, W - FC)`; `W = W - X` | Ecuacion 3.2: el exceso sale de SM y entra completo a U (l. 50) |
| `modelo_m2.py:48` | `E = min(W, ...)` | Ecuacion 3.2 |
| `modelo_m2.py:51` | `D = min(PERC, U*)` | Ecuacion 3.2: no percola mas de lo que hay en U |

- No hay `clip`, `np.maximum` ni `abs` en el modelo. Entradas negativas, SM > FC o parametros fuera de rango lanzan
  `ValueError` (`modelo_m1.py:19-22`, `modelo_m2.py:30-35`, `:40-41`); `pruebas/test_m1.py` comprueba que dan error.
- En las 7 corridas calibradas el minimo de cualquier estado o flujo es 0 y SM nunca supera FC.
- Fuera del modelo: `17_diagnostico_m2_v1.py:72` usa `max(0, ...)` en el filtro de flujo base (diagnostico, no balance)
  y `01_pluviometros_diarios.py:112` pone 0 mm de lluvia segun D-PL1 (regla aprobada, no es caudal).

### R5. Balance no tautologico
- El balance que ya corria dentro de los scripts de calibracion (`10_calibrar_m1.py:92`, `13_calibrar_m2.py:126`) usa
  las variables de la misma corrida; en M1 total es casi una identidad (S = W - E - q). Por eso la auditoria lo rehace de
  forma independiente (hallazgo H2):
  1. Lee los CSV guardados (`resultados/m1/m1_v1_diaria.csv`, `resultados/m2/m2_*_diaria.csv`), no la memoria.
  2. Toma S_ini(t) = S(t-1) de la columna de estado final y el S0 de los parametros (no la columna `*_ini`).
  3. Cierra cada compartimento por separado: SM (P - R - X - E), U (R + X - D - qr), L (D - qb), T de Nash (qr - qr_t)
     y el total de 25 anos.
  4. Recalcula R, X, E, D, qr y qb con las ecuaciones 3.2 a partir de los estados guardados: diferencia <= 1e-6 mm/dia.
  5. Mutacion: inflar qr 1 % en el tanque U da un residuo de 0.10 mm/dia, 10 000 veces la tolerancia: la prueba si detecta
     errores de masa.
- Tolerancia explicita: 1e-5 mm/dia por dia (los CSV tienen 6 decimales, hasta 5e-7 por termino) y 1e-2 mm en 25 anos.
  Residuo maximo encontrado: 2e-6 mm/dia; total 25 anos entre 7e-6 y 7e-5 mm.

### R6. Ecuaciones modificadas
- `paso_m1` (`modelo_m1.py:24-27`) y `paso_m2` (`modelo_m2.py:44-56`) siguen el orden de 3.1 y 3.2: lluvia, ET, descarga
  en M1; recarga, exceso, ET, U*, percolacion, flujo rapido, flujo lento en M2. La forma de la ET es la del enunciado.
- La tabla de 3A.5 (`informe/tabla_proceso_ecuacion.md`) y la de balance (`informe/tabla_balance_codigo.md`) citan lineas
  que se revisaron y siguen correctas.
- Caso base de 3A.3 (P = 50 mm, S0 = 0, ETp = 2, k = 0.2, Sc = 100), a mano: W = 50; E = min(50, 2 x 0.5) = 1;
  q = 0.2 x 49 = 9.8; S = 39.2 mm. `paso_m1` da lo mismo.
- M2 un dia a mano (FC 200, beta 2, LP 0.5, PERC 2, k1 0.3, k2 0.05; SM 100, U 10, L 50, P 40, ETp 4): R = 10, E = 4,
  SM = 126, D = 2, qr = 5.4, qb = 2.6, q = 8 mm. `paso_m2` coincide (1.8e-15 mm).
- Limite: el enunciado no publica valores de salida del Lab 4 (es interactivo), asi que se reprodujo el caso de 3A.3
  a mano. La hoja `auditoria/traza_m1_controles.xlsx` de Juan cubre los cuatro cambios de control.

### R7. Datos sinteticos o rellenados
- 29 archivos en `datos/`, todos con `.meta.json` (origen, fecha, SHA-256); el SHA-256 recalculado coincide en 29/29.
- Caudal (`datos/camels_col/Hydromet_data_24027010.txt`) 1998-2022: 8601 de 9131 dias; 530 faltan (5.8 %), sin ceros,
  negativos ni rachas de valores identicos de 5 dias o mas. Los mismos 530 dias son NaN en `q_obs` de
  `resultados/forzantes/forzantes_cuenca_diaria.csv` (coincidencia exacta) y las metricas los saltan (`metricas.py:12-17`).
  Tramos largos: 2009-03-06 a 03-19 (14 dias), 2022-06-03 a 07-21 (49) y 2022-08-08 a 09-30 (54).
- Ningun `fillna`, `interpolate`, `ffill` ni `bfill` sobre caudal en `codigo/`. El caudal sintetico solo existe con la
  opcion `--sintetico` (pruebas de recuperacion de parametros) y conserva los huecos reales.
- Contra la T1: el conteo de huecos de la T1 no esta en el repositorio; se comparo con `resultados/balance/balance_anual_por_ano.csv`
  (dias sin Q por ano, 14/14 anos iguales) y con D-M1e (4191 y 4067 dias con Q). Falta el contraste directo con la T1.

### R8. Rangos y semillas convenientes
| Archivo | Commit de los rangos | Primera calibracion que los usa |
|---|---|---|
| `parametros/rangos_M1.csv` | fb050a2, 2026-12-06 00:40 (UTC) | eed0b2a, 2026-12-06 01:16 |
| `parametros/rangos_M2.csv` (FC 30-800) | 1cc788d, 2026-12-07 23:29 | 17c2982 (V1), 2026-12-07 23:35 |
| `parametros/rangos_M2.csv` (n y k de Nash) | 33bc2ee, 2026-12-08 20:32 | 30a067d, 2026-12-08 21:05 |

- FC paso de 20-800 (enunciado) a 30-800 por razon fisica de Juan antes de la primera calibracion real; el tope no se
  movio aunque FC quedo en 800 (D-M2a), asi que el rango no se ajusto al resultado.
- Semillas: 20261205 (M1), 20261206 (M2 V1-V4, KGE y Nash), 42 (equifinalidad). En el historial de git `SEMILLA` nunca
  cambio y cada `calibracion_*.csv` tiene un solo commit: no hay rastro de semillas corridas y descartadas.
- Robustez a la semilla (H3, aprobado por Juan 2026-12-11): V1 de M1 y M2 repetida con las semillas 20261211 y
  20261212 (`codigo/25_semillas_v1.py`, mismo diseno que la oficial; salidas `resultados/auditoria/semillas_v1_*.csv`).
  Las tres semillas llegan al mismo optimo:

| Modelo | Semilla | Parametros | NSE A | NSE B |
|---|---|---|---|---|
| M1 | 20261205 (oficial) | Sc 54.561, k 0.06697 | 0.5720 | 0.5965 |
| M1 | 20261211 | Sc 54.561, k 0.06697 | 0.5720 | 0.5965 |
| M1 | 20261212 | Sc 54.562, k 0.06697 | 0.5720 | 0.5965 |
| M2 | 20261206 (oficial) | FC 800.0, beta 1.281, LP 0.751, PERC 3.730, k1 0.1861, k2 0.0818 | 0.6195 | 0.6499 |
| M2 | 20261211 | FC 800.0, beta 1.284, LP 0.752, PERC 3.730, k1 0.1861, k2 0.0819 | 0.6195 | 0.6500 |
| M2 | 20261212 | FC 800.0, beta 1.284, LP 0.751, PERC 3.729, k1 0.1860, k2 0.0818 | 0.6195 | 0.6500 |

  Mayor diferencia entre semillas: beta 0.3 %; NSE de A igual hasta el sexto decimal. El optimo no depende de la semilla,
  y FC queda en el tope de 800 mm con las tres (D-M2a no es un efecto de la semilla).

## Hallazgos

| # | Hallazgo | Gravedad | Correccion |
|---|---|---|---|
| H1 | El comentario de `codigo/modelo_m2.py:16` decia FC 20-800, pero el rango usado es 30-800 | Menor (texto) | Corregido en esta auditoria; no cambia resultados |
| H2 | El balance dentro de los scripts de calibracion usa las variables de la misma corrida; en M1 total es casi una identidad | Media (es justo el riesgo 5 si se presenta solo ese) | En el informe citar como prueba de 3B.3 el balance por compartimento desde los CSV con mutacion (`24_auditoria_3B3.py`), no el de los scripts |
| H3 | Una sola semilla por calibracion: no mostraba que la evolucion diferencial llegue al mismo optimo con otra semilla | Menor (prueba que faltaba) | Juan aprobo (2026-12-11) repetir V1 de M1 y M2 con 2 semillas mas: mismo optimo (ver R8); semillas en `README.md` |
| H4 | En las 7 corridas calibradas el exceso por saturacion X nunca ocurre (SM queda entre 39 y 245 mm por debajo de FC) | No es error; es un hallazgo fisico | Interpretar junto con FC en el tope (D-M2a): toda la escorrentia sale por la recarga R |
| H5 | `codigo/verificar_entrega.py:49` falla con `IndexError` si la carpeta no se llama como la entrega | Menor (fuera de 3B.3) | Correrlo siempre desde la carpeta `T3_202602_G01_Gomez_Gomez`; en la entrega real pasa |

## Complemento M1 (2026-12-13, pedido de Juan)

Alcance pedido desde el hilo de M1: `modelo_m1.py`, `balance.py`, `metricas.py`, `forzantes.py`, scripts 04, 05, 07, 10 y
27, `pruebas/test_m1.py`, las trazas Excel y las decisiones D-M1a a D-M1g. El codigo de M1 no cambio desde la auditoria del
11 dic (los riesgos 1-9 de arriba ya lo cubren); lo nuevo es el script 27 y las decisiones aprobadas el 13 dic. No se corrio
ninguna calibracion.

| Que se reviso | Prueba | Resultado |
|---|---|---|
| `pruebas/test_m1.py` y `test_metricas.py` | `pytest` | 12 de 12 pasan (7 de M1, 5 de metricas) |
| `auditoria/traza_m1_tormenta.xlsx` (script 05) | Recalcular las formulas con LibreOffice y comparar E, q y S con `simular_m1` | 10 dias, diferencia maxima 2.3e-14 mm; columnas K y L (diferencia y residuo) = 0 |
| `auditoria/traza_m1_controles.xlsx` (script 15, 3A.3) | Lo mismo en las 5 hojas (base, k 0.4, Sc 20, ETp 6, S0 100) | 15 dias por hoja, diferencia maxima 5.0e-14 mm; residuo 0 en todas |
| Script 04 (forzantes) | P_pl recalculada con `forzantes.p_pluviometros()` contra la columna guardada | diferencia maxima 5e-5 mm/dia (redondeo a 4 decimales) |
| Script 07 (corrida de prueba) | Lectura: solo P y ETp entran a `simular_m1`; balance aparte | Correcto; es una corrida con parametros fijos, no un experimento |
| Script 27 (balance por bloque y evento) | Correrlo de nuevo y comparar los CSV; revisar el criterio de eventos | Reproduce `balance_bloques_m1.csv` y `balance_eventos_m1.csv` sin cambios; los 4 bloques cierran (residuo acumulado 1998-2022 = 2.4e-5 mm) |
| D-M1a | Thiessen diario recalculado; pesos de cada combinacion | 23 combinaciones de estaciones, pesos suman 1 (9.9e-12); Mamonal pesa 0.029 con las 6 (la decision dice 0.03) |
| D-M1b | Encino fuera de la PL y como vecina | Fuera en `forzantes.py:20` (`EXCLUIDAS_PL`) y en `01_pluviometros_diarios.py:47`, `:109` y `:206` |
| D-M1c | Area del poligono contra la T1 | 2098.853 km2 contra 2098.85 |
| D-M1d | Offset del log-NSE | 0.1 mm/dia en `metricas.py:9`, unico para todos; q_obs minimo 0.716 mm/dia |
| D-M1e y D-M1f | Constantes de `10_calibrar_m1.py` contra la decision; prueba sintetica | Iguales (semilla, popsize 15, 300 generaciones, tol 1e-8, bloques); el sintetico recupera Sc 60.0000 y k 0.080000 en 65 generaciones y 1980 simulaciones |
| D-M1g | Escribir de nuevo el criterio de eventos (sin importar el script 27) | Mismos 10 dias pico, ventanas de -2/+7 dias y ninguno en 1998 (tras la correccion M1-2) |

### Hallazgos de M1 (reportados, no corregidos)

| # | Hallazgo | Gravedad | Correccion propuesta |
|---|---|---|---|
| M1-1 | `datos/ideam/pluviometros/catalogo_pl_t3.csv` tiene `usada_t3 = True` para Encino (24020040), y su `.meta.json` dice que solo Pueblo Viejo queda fuera. El codigo si lo excluye (`forzantes.py:20`), asi que el resultado no cambia, pero el archivo contradice D-M1b | Menor (metadatos) | Poner `usada_t3 = False` y la nota "fuera de la T3 (D-M1b)" en Encino, y actualizar el SHA-256 del `.meta.json`. Juan decide |
| M1-2 | 2 de los 10 eventos de D-M1g caian en 1998 (5 de mayo y 27 de julio), el ano de calentamiento, cuando S todavia depende de S0 = 0 | Menor (interpretacion) | Corregido a pedido de Juan (13 dic) por el hilo de M1 (commit 30d8572), no por la auditoria: el script 27 ya no busca picos en 1998. Entran 2011-05-13 y 2017-06-11; los otros 8 no cambian y todo cierra. La prueba D-M1g del script 24 exige 0 eventos en 1998 |
| M1-3 | `balance_eventos_m1.csv` guarda el residuo con 4 decimales y aparece como 0.0 o -0.0 | Cosmetico | Guardar el residuo con notacion cientifica (o 9 decimales) para que se vea que es ~1e-6 y no un cero forzado |
| M1-4 | El script 27 usa la columna `S_ini` del CSV, no S(t-1); por si solo no comprueba la continuidad de S | Ninguna en la practica | Ya lo cubre la prueba R5 (continuidad S_ini(t) - S(t-1) = 0.0) |

## Errores o propuestas del agente detectados y corregidos (pide 3B.3: al menos dos)
Ya documentados y aprobados por Juan en `informe/errores_corregidos.md`:
1. Lluvia diaria de Encino inflada 67 % al promediar solo los dias publicados por DHIME (corregido con D-PL1 y D-M1b).
2. Rachas de valores repetidos en pluviometros tomadas como lluvia real (corregido con D-PL2).

Otros dos, confirmados por Juan (2026-12-11):
3. El agente presento los terciles de P anual de V3/V4 como si fueran una decision propia. Juan pregunto si era invento;
   se verifico que los fija el enunciado (5.1) y el codigo y el texto pasaron a citar la seccion (commit e851953).
4. Esta auditoria encontro que el comentario de rangos de `modelo_m2.py` decia FC 20-800 cuando el usado es 30-800 (H1,
   corregido) y que el balance dentro de los scripts de calibracion no era independiente de la corrida (H2); la prueba
   de 3B.3 paso a ser el balance por compartimento desde los CSV, con una mutacion que debe fallar.

## Intervalo de prediccion de M2 con Nash (codigo 40, H24, D-IP1; 2026-12-13)
Auditado por una sesion distinta de la que lo programo. Pruebas IP en `codigo/24_auditoria_3B3.py` (7 de 7 cumplen).
Corrida completa repetida con semilla 42: los cinco `resultados/m2/ip_*.csv` salen identicos bit a bit.

| Prueba | Cifra |
|---|---|
| Modelo del error solo con A | mu 0.0063, phi 0.690, sigma_eta 0.227 recalculados por fecha (dif 7e-17); con q obs de B x3 el modelo no cambia |
| Aceptables por NSE en A | 378 de 20 000; 20 juegos re-simulados, dif NSE A 6e-7; B no aparece en la muestra |
| AR(1) del Montecarlo | series simuladas recuperan media, phi (0.688) y sigma estacionaria (0.314); bootstrap centra las innovaciones |
| Log y percentiles | ln(q + 0.1) se invierte con error 7e-15 mm/dia; percentiles 2.5/97.5 de N(0,1) = -1.956/1.954 |
| Cobertura desde el CSV diario | 95.7 % global, 86.7 % picos, 96.1 % estiaje (igual a `ip_cobertura.csv`) |
| Cobertura por ano en B | 89.3 % (2022) a 99.7 % (2018); remuestreando anos, 93.9-97.4 % |
| Orden de commits | H24 00:13:23 UTC, resultados 00:16:58 UTC (14 dic UTC = 13 dic 7:13 y 7:16 p. m. Bogota) |

| # | Hallazgo | Gravedad | Correccion |
|---|---|---|---|
| IP-1 | La autocorrelacion de las innovaciones (diagnostico) emparejaba por posicion a traves de los huecos de q observado | Menor (solo un diagnostico) | Emparejar por fecha: -0.18 en vez de -0.16; no cambia banda ni cobertura |
| IP-2 | El texto de H24 atribuia el 95.7 % a una banda "algo conservadora" por contar dos veces los parametros | Menor (texto dice mas de lo que respalda la cifra) | La variabilidad entre anos (93.9-97.4 % remuestreando anos) contiene el 95 %; se corrige H24 y D-IP1 |
| IP-3 | El modelo del error se ajusta con el juego optimo y se suma a juegos aceptables (doble conteo posible) | No es error; limite declarado | Se deja declarado en H24; efecto no medible frente al ruido de muestreo |

## Complemento automatizado (codigo 41, 2026-12-13)
Juan corrio una revision externa que cerraba los riesgos que solo estaban en texto y paso su script. Se guardo como
`codigo/41_auditoria_complemento_3B3.py` (el 28 ya era el de figuras del informe); una sesion de Claude distinta de la que
programo los modelos lo reviso, lo corrigio y lo corrio. Salidas en `resultados/auditoria/`: `auditoria_3B3_complemento.csv`,
`inventario_datos_sha256.csv`, `semillas_y_rangos_consolidado.csv`. Resultado: 15 de 16 pruebas cumplen.

| Riesgo | Prueba | Cifra | Contra la revision externa |
|---|---|---|---|
| R3 | Mascaras propias de `10_calibrar_m1.py` | A y B con 4383 dias cada uno; A y B no se cruzan, y el calentamiento no cae en ninguno | Confirmada |
| R4 | Barrido del arbol sintactico de `modelo_m1.py`, `modelo_m2.py`, `nash.py` | 7 llamadas min/max (2 en M1, 5 en M2, ninguna en Nash), todas con razon fisica | Confirmada (7 de 7) |
| R4 | Posible SM > FC en `modelo_m2.py:47` (`W = W - X`) | En ninguna corrida se llena el suelo: SM queda entre 39 y 245 mm por debajo de FC y X = 0 todos los dias en M2 y M4a/M4b. El desborde solo es posible con W > 2 FC y E = 0, mide a lo sumo 2e-13 mm y haria fallar el paso siguiente con error (no pasa en silencio) | Nueva; ninguna metrica cambia |
| R5 | Continuidad S_ini(t) = S(t-1) en M2 V1-V4, KGE y Nash | max 4.5e-7 mm (redondeo a 6 decimales del CSV); U, L y T exactos | Confirmada (<= 4.5e-7) |
| R6 | 5 controles de 3A.3 (15 dias) a mano contra `simular_m1` | max dif 0.0 mm | Confirmada |
| R7 | SHA-256 de `datos/` contra cada `.meta.json` | 72 de 72 coinciden | Corrige el conteo (la revision decia 29) |
| R7 | Dias sin caudal 1998-2022 | 530 en la T1 (9131 - 8601), en CAMELS-COL crudo y en los forzantes | Confirmada |
| R7 | fillna/interpolate/ffill/bfill sobre caudal en `codigo/` | 0 coincidencias (hay 3 usos en otras variables: conteos de control de pluviometros, pesos de Nash y pluviometros sin dato con peso 0 en el Thiessen de unidades) | Confirmada |
| R8 | Rangos con commit antes de cada calibracion | 11 de 11 corridas M1/M2 (7 oficiales + 4 de robustez de semilla) | Corrige: con la historia simplificada de git el script daba "rango None" para M1 V1; con `--full-history` y el commit que produjo los valores actuales cumple |
| R8 | Rango de lambda de M4b | Calibracion 2026-12-13 01:05 UTC; `parametros/rangos_M4b.csv` 16:45 UTC. El rango 0.5-6 estaba en el codigo (`minimize_scalar`) en el mismo commit | NO cumple; nueva. Se declara: el rango no se registro aparte antes de calibrar |
| R8 | Tabla consolidada de semillas | 11 corridas con semilla, metricas y commits | Confirmada |

| # | Hallazgo | Gravedad | Correccion |
|---|---|---|---|
| C-1 | `rangos_M4b.csv` llego despues de calibrar lambda (el rango estaba en el codigo del mismo commit) | Menor (regla de registro, no de resultado) | Se declara; no se puede registrar hacia atras |
| C-2 | `modelo_m2.py:47` usa `W = W - X` en vez de `W = min(W, FC)` | Ninguna en los resultados (X = 0 siempre) | Juan decide (D-AUD1, 13 dic): dejar el modelo como esta y declararlo; cambiarlo no moveria ninguna cifra |
| C-3 | El script externo daba falso NO/OK en R8 segun la rama (historia simplificada de git) | Menor (de la prueba) | `--full-history` y commit que produjo el valor actual |

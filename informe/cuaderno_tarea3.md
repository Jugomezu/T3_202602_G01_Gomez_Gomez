# Cuaderno de predicciones · Tarea 3 · Hidrología 202602

Grupo del curso y equipo: G01 · Juan Pablo Gómez y Andrea Gómez Mahecha
Exportado: 13/12/2026, 7:22:54 p. m. (página del curso) y 13/12/2026, 9:01:23 p. m. (copia local); fusionados el 13/12/2026, 9:05 p. m.

## Autoverificación · Sección 1
_4/12/2026, 5:50:27 p. m._

- Contexto: —
- Predicción: —
- Resultado: 2 de 2 correctas al primer intento

## Autoverificación · Sección 2
_4/12/2026, 6:43:11 p. m._

- Contexto: —
- Predicción: —
- Resultado: 3 de 3 correctas al primer intento

## Autoverificación · Sección 3
_10/12/2026, 4:51:51 p. m._

- Contexto: —
- Predicción: —
- Resultado: 2 de 3 correctas al primer intento

## Orden de operaciones · predicción
_10/12/2026, 5:24:58 p. m._

- Contexto: S₀ 40 mm; P 30 mm; ETp 4 mm/d; k 0.2
- Predicción: Prácticamente igual
- Resultado: B · descarga primero (Q acumulado A 102.5 mm, B 106.7 mm)
- Explicación: La predicción se basaba en la premisa de que en los dos ordenes se está simulando el mismo escenario físico, y que entonces habiendo pasado tantos días la diferencia entre los dos escenarios sería despreciable. Adicionalmente el resultado que da nos parece que sigue siendo muy similar, pues la diferencia relativa es de menos de 4.5%.

## Autoverificación · Sección 3B
_10/12/2026, 5:37:27 p. m._

- Contexto: —
- Predicción: —
- Resultado: 2 de 2 correctas al primer intento

## Encuentra el error del agente
_10/12/2026, 5:42:09 p. m._

- Contexto: —
- Predicción: —
- Resultado: 5 de 7 errores encontrados al primer intento

## Autoverificación · Sección 4
_10/12/2026, 5:43:58 p. m._

- Contexto: —
- Predicción: —
- Resultado: 1 de 3 correctas al primer intento

## Autoverificación · Sección 3A
_13/12/2026, 7:15:54 p. m._

- Contexto: —
- Predicción: —
- Resultado: 2 de 2 correctas al primer intento

## Calibración manual · predicción del NSE en validación
_13/12/2026, 8:28:45 p. m._

- Contexto: parámetros {"FC":250,"beta":2,"LP":0.7,"PERC":2,"k1":0.3,"k2":0.05}; NSE_A 0.58
- Predicción: 0.5
- Resultado: -0.31
- Explicación: Para este laboratorio usé los parámetros predeterminados, que ajustaban medio bien en A. Pensé que el NSE sería muy similar entre ambas versiones porque no consideré la posibilidad de que hubieran cambios climáticos o de condiciones hidrológicas entre años. Con los parámetros que funcionaron para A, hubo errores muy altos en B, esto es porque en los ultimos meses de 2001 hubo una sequía importante, entonces 2002 empieza con los tanques muy vacíos, pero los parámetros están ajustados para el estado de los tanques iniciando 2001, que estaban más llenos. Esto hizo que se sobreestimaran mucho los picos y también los momentos secos del año, pero lo que más afecta el NSE es el error en los picos. Los parámetros que pueden ser culpables son FC, que define el tamaño del tanque que se puede llenar con SM (y con el mismo SM un FC más pequeño implica que el tanque está más lleno), y Beta, que rige qué cantidad sale al caudal dependiendo de cuan lleno esté SM. Ambos dan lugar a error por la misma ecuación R=P(SM/FC)^Beta: FC bajito aumenta SM/FC, y cuando SM/FC es menor a 1, un Beta bajito también aumenta R, que se traduce en un q más alto. 

Calibrando a mano posteriormente encontramos que es mejor un FC alrededor de 550mm y beta alrededor de 1.9, y ahí cuadra mucho mejor.

## Calibración manual de M2 · resumen
_13/12/2026, 8:48:22 p. m._

- Contexto: parámetros actuales {"FC":126,"beta":2.3,"LP":0.77,"PERC":0.2,"k1":0.25,"k2":0.013}; 200 conjuntos guardados
- Predicción: —
- Resultado: NSE_A actual 0.24, NSE_B -2.19; mejor NSE_A 0.77; 2 conjuntos aceptables con δ = 0.05; ajustes después de ver B: 2171

## Autoverificación · Sección 5
_13/12/2026, 8:49:52 p. m._

- Contexto: —
- Predicción: —
- Resultado: 3 de 3 correctas al primer intento

## Triángulo textural · predicción de AWC
_13/12/2026, 8:50:12 p. m._

- Contexto: —
- Predicción: Arena
- Resultado: Franco limoso (AWC: arena 1, franco limoso 136, arcilla 76 mm/m. La arcilla retiene mucha agua, pero gran parte a succiones mayores que el punto de marchitez. Con los parámetros medios de la clase arena, el suelo drena casi por completo antes de 330 cm: por eso en suelos arenosos la capacidad de campo suele definirse a succiones menores (100 cm o menos).)
- Explicación: Fallé porque no pensé mucho, estaba muy seguro de una preconcepción que tenía de que, como la arena es mucho más porosa, tenía más capacidad de almacenar agua, pero no consideré la contraparte obvia, que es que la arena también es mucho más permeable y pierde su agua rápido

## Autoverificación · Sección 6
_13/12/2026, 8:54:14 p. m._

- Contexto: —
- Predicción: —
- Resultado: 2 de 3 correctas al primer intento

## Laboratorio de modelos · predicción del caudal
_13/12/2026, 9:00:29 p. m._

- Contexto: M2; tormenta 137 mm; humedad inicial 100 %; capacidad 30 mm; k 0.9
- Predicción: pico 90.4 mm/d el día 24; volumen 208.6 mm
- Resultado: pico 112.7 mm/d el día 5; volumen 192.6 mm; r = 0.29
- Explicación: Acertamos porque usamos condiciones muy extremas, que dan lugar a picos muy altos y un río seco si no hay tormenta

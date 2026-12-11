# H15: M2 con y sin cascada de Nash sobre qr (transito)

Juan aprueba los rangos de n y k, cierra la hipotesis y autoriza correr (2026-12-08, 3:32 p. m.): "Si. Correla".
Rangos: n 1-6, k 0.05-2 dias (`parametros/rangos_M2.csv`).

Texto de Juan tal cual (2026-12-08, 1:00 p. m. a 3:31 p. m., hora de Colombia), escrito antes de correr M2 con
cascada, despues de ver los resultados de V1-V4 y KGE sin cascada. Detalle en
`informe/textos_juan/H15_nash_borrador_respuestas.md`.

Fecha y autor: 2026-12-08, Juan Pablo Gomez.

Contexto: Tc de la T1 con pendiente medida (Kirpich 9.8 h, Chow 10.2 h, Johnstone 3.7 h), menor que un dia. M2 sin
cascada (V1): k1 = 0.186 1/dia, picos en 54 % del observado.

Que espero y en que direccion:
- n*k: "Espero que n*k esté alrededor de medio dia"
- Picos: "Se disminuyen aun mas, pierde precision?"
- NSE frente a M2 sin cascada: "El cambio es muy poco"
- k1: "que aumente, para que la cascada tome una parte de su trabajo de amortiguar."

Que resultado me haria cambiar de idea (Juan escoge las ideas 4 y 2 que le dio Claude):
- Si los picos quedan mas cerca del observado que sin cascada (mas de 54 %).
- Si la calibracion da n*k mayor de 1 dia.

## Resultado contra la hipotesis (agregado 2026-12-08, DESPUES de correr; el texto de arriba no cambia)

Fuente: hilo de M2, rama claude/project-thread-z3crla, commit 30a067d. Comparacion contra V1 (sin cascada).

Veredicto: RECHAZADA por los dos criterios de Juan, aunque por margenes chicos.
- n*k cerca de medio dia: no. n*k = 1.12 dias (n = 6.0, en el tope del rango; k = 0.186 dias). Se cumple el criterio "n*k mayor de 1 dia".
- Picos bajan aun mas: no. Picos en B 55.6 % del observado (V1 53.6 %); en A 57.1 % (V1 54.6 %). Se cumple el criterio "mas de 54 %".
- NSE cambia muy poco: si. NSE B 0.664 (V1 0.650); KGE B 0.723 (V1 0.697).
- k1 aumenta: si. k1 = 0.291 1/dia (V1 0.186).
- Otros: FC 506 mm (ya no topa), beta 0.50 (tope inferior), LP 0.34, PERC 4.4, k2 0.082, qb/q 0.79. Balance cierra (1e-13 mm).
- Cuidado: n*k no esta bien identificado. Objetivo plano (4537 juegos a menos de 0.005 de NSE del mejor, con n*k 0.89-1.41 dias y k1 0.22-0.45; n*k y k1 se compensan). En la prueba sintetica (n*k real 0.8 dias) la calibracion devolvio 2.0 dias.

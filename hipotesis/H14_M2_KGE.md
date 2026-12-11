# H14: M2 calibrado con KGE en A (1999-2010) y evaluado en B (2011-2022)

Juan confirma la direccion y cierra la hipotesis (2026-12-08, 12:22 p. m.): "si". No autoriza aun correr KGE.

Texto de Juan tal cual (2026-12-07, 7:05 p. m., y 2026-12-08, 12:21 p. m., hora de Colombia), escrito antes de calibrar,
despues de la explicacion de Claude sobre NSE y KGE (Gupta et al. 2009). Detalle en
`informe/textos_juan/H14_borrador_respuestas.md`.

Fecha y autor: 2026-12-07 y 2026-12-08, Juan Pablo Gomez.

Que espero y en que direccion:
- "Espero que los picos al calibrar con KGE sean más cercanos al tamaño de los reales, pero me imagino que habrá por
  ejemplo más falsos positivos"
- Los falsos positivos: "le pega mas al NSE"
- Parametro que agranda los picos: "k1"
- En B, frente a V1: NSE menor y KGE mayor (pregunta de Claude confirmada por Juan: "si", 12:22 p. m.)

Por que (mecanismo fisico): KGE exige que la variabilidad simulada iguale la observada (alfa = 1); NSE tiende a
achatarla (resumen de la explicacion de Claude, aceptada por Juan).

Que resultado me haria cambiar de idea: "Si k1 no sale mayor que en V1"


## Resultado contra la hipotesis (agregado 2026-12-08, DESPUES de correr; el texto de arriba no cambia)

Fuente: `resultados/m2/calibracion_*.csv` y `diagnostico_*_resumen.csv` (rama claude/project-thread-z3crla, commit 22581e2). Picos = 1 % de dias mas altos, como % del observado. Revisado por Juan (2026-12-08, 3:23 p. m.: "Ok registra esos findings").

Veredicto: NO RECHAZADA (criterio de Juan: k1 no mayor que en V1; k1 salio 0.233 contra 0.186).
- Picos mas cercanos: si (62 % contra 54 %).
- NSE B menor: si (0.616 contra 0.65). KGE B mayor: si (0.80 contra 0.70); sigma_sim/sigma_obs 0.97 contra 0.77.
- Mas falsos positivos: no; menos dias con sim > 1.5 obs (10.3 % contra 12.7 %). El costo fue subestimar caudales bajos: dias con sim < 0.5 obs 7.0 % contra 2.4 %.
- Parametros: FC 123 mm (lejos del tope), beta 0.50 (tope inferior), LP 0.27. Ajuste parecido con FC muy distinto: indicio de equifinalidad.

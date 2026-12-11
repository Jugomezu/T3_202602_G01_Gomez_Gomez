# H17: equifinalidad de M2 (muestreo independiente, enunciado 6.3)

Juan confirma el metodo, cambia la semilla a 42 y cierra la hipotesis (2026-12-10, 4:13 p. m.): "Semilla 42 ... Hipotesis final".

Texto de Juan tal cual (2026-12-09, 6:53 p. m., a 2026-12-10, 4:12 p. m., hora de Colombia), escrito antes de correr.
Las preguntas y pistas de Claude estan en `informe/textos_juan/H17_equifinalidad_borrador_respuestas.md`.

Fecha y autor: 2026-12-09 y 2026-12-10, Juan Pablo Gomez.

Metodo (enunciado 6.3; propuesto por Claude, aprobado por Juan): 2000 juegos por hipercubo latino dentro de
`parametros/rangos_M2.csv` (sin Nash), descartando los que no cumplan k2 < k1; semilla 42 (la escoge Juan). Juego aceptable: NSE de
calibracion (bloque A, 1999-2010) a menos de 0.06 del optimo de V1. Si no salen 20, se amplia la muestra. Se comparan
distribuciones y correlaciones de parametros, y envolventes de q, ET y SM en validacion (bloque B). Las envolventes no
son intervalos probabilisticos.

Umbral: "Tal vez menos de 0.06? Si la diferencia entre V1 y V2 fue 0.04, creo que se puede dar un margen, no?"
(justificacion: la diferencia de NSE que ya produce cambiar los anos de calibracion, 0.04, mas un margen).

Que espero y en que direccion:
- Cuantos pasan: "Imagino que pasan pocos, existen muchas combinaiones posibles y muchas deben dar resultados absurdos"
- Parametro que mas varia: "Parece que el que más varía es FC, y supongo que será compensado por cambios en otros parámetros"
- Envolventes: "q tendría la menor envolvente, porque es la variable para la que se optimiza. ET depende principalmente
  de q, que ya definimos que debería ajustar bien, y P, que es un dato de entrada y no depende del modelo. Por lo tanto
  creo que las envolventes serán más anchas en SM y se compensarán con otros parámetros."

Que resultado me haria cambiar de idea: "Definitivamente me sorprendería si muchos pasan, también la 2." (ideas 1 y 2
de Claude):
1. Si pasan muchos, mas del 10 % de los 2000.
2. Si FC no es el que mas varia (dispersion de los aceptables como fraccion de su rango), o si no aparece correlacion entre FC y ningun otro parametro.

## Resultado contra la hipotesis (agregado 2026-12-10, DESPUES de correr; el texto de arriba no cambia)

Fuente: hilo de M2, rama claude/project-thread-z3crla, commit 3c1da6b (`codigo/20_*`, `resultados/m2/equifinalidad_*.csv`).
Muestra: 2000 juegos (LHS, semilla 42), 1717 con k2 < k1. Umbral: NSE en A >= 0.6195 - 0.06 = 0.559. El mejor juego
muestreado llego a NSE 0.607 (no alcanza el optimo de V1).

Veredicto: se cumple la primera parte del criterio 2 (FC no es el que mas varia); el criterio 1 no se cumple.
- Pasan pocos: si. 61 aceptables = 3.6 % de los validos (3.05 % de los 2000); 20 o mas, no se amplio la muestra.
  Criterio 1 (mas del 10 %) no se cumple.
- FC es el que mas varia: no. Dispersion entre aceptables como fraccion del rango (IQR | min-max): FC 0.38 | 0.96,
  beta 0.19 | 0.67, LP 0.37 | 0.99, PERC 0.52 | 0.97, k1 0.11 | 0.29, k2 0.25 | 0.78. Por IQR lo supera PERC; por
  min-max FC, LP y PERC empatan casi (0.96-0.99). k1 es el mejor identificado. FC aceptable de 54 a 791 mm.
- FC compensado por otros parametros: si. Correlaciones (Pearson; Spearman parecido): FC-beta 0.61, FC-LP 0.38,
  FC-k2 0.32, FC-PERC 0.10, FC-k1 0.09. Otras: beta-LP 0.54, PERC-k1 0.58, PERC-k2 0.53.
- Envolvente mas ancha en SM: si. Ancho relativo diario en B (media del ancho min-max / media de la mediana): SM 1.70,
  q 0.51, ET 0.34. En medias del bloque B: SM 22-649 mm (1.73), ET 2.36-3.20 mm/dia (0.29), q 3.08-3.91 mm/dia (0.25).
- q con la envolvente mas angosta: depende de la escala. En la media de B si (0.25 contra 0.29 de ET); dia a dia no
  (ET 0.34 contra q 0.51).
- Cuidados: 61 juegos son pocos; los aceptables se escogen solo por NSE en A; las envolventes son rangos, no intervalos
  de confianza.

## Prueba de robustez con 200 000 juegos (D-M2c; agregado 2026-12-10, despues de correr)

Fuente: hilo de M2, rama claude/project-thread-z3crla, commit db4bbb3 (`resultados/m2/equifinalidad_*_200k.csv`). Mismo
metodo y semilla; la muestra oficial de 2000 no cambia.
- Aceptables: 5069 = 2.96 % de 171 234 validos (2000 juegos: 3.55 %). Mejor NSE en A 0.6144 (optimo V1 0.6195). El
  criterio 1 sigue sin cumplirse.
- Dispersion (IQR | min-max, fraccion del rango): FC 0.35 | 1.00, beta 0.25 | 0.99, LP 0.40 | 1.00, PERC 0.50 | 1.00,
  k1 0.10 | 0.54, k2 0.27 | 0.91. FC sigue sin ser el que mas varia (PERC y LP lo superan por IQR); k1 sigue siendo el
  mejor identificado. FC aceptable de 31 a 800 mm, todo el rango.
- Correlaciones de FC (Pearson): beta 0.31, k2 0.17, LP 0.12, k1 0.10, PERC 0.03 (con 2000: 0.61, 0.32, 0.38). Con la
  muestra grande la compensacion de FC con otros parametros se debilita: queda clara solo con beta. Las mas fuertes:
  beta-LP 0.62, PERC-k1 0.51, PERC-k2 0.43, k1-k2 0.40.
- Envolventes min-max en B (ancho diario | ancho de la media de B): q 0.72 | 0.29, ET 0.45 | 0.34, SM 1.92 | 1.91.
  SM sigue siendo la mas ancha. Las envolventes min-max se ensanchan al haber mas juegos (el min y el max dependen del
  tamano de la muestra).
- Conclusiones de H17 que se sostienen: pasan pocos (~3 %), FC no es el que mas varia, k1 es el mejor identificado, SM
  tiene la envolvente mas ancha. La que cambia: FC compensado por otros parametros, que con 2000 juegos parecia clara
  (beta, LP, k2) y con 200 000 queda solo con beta (0.31).

## Envolventes 5-95 % de juegos aceptables (D-M2d; agregado 2026-12-10, despues de correr)

Fuente: hilo de M2, rama claude/project-thread-z3crla, commit 0f5ca27 (`resultados/m2/equifinalidad_envolventes_B*.csv`,
`equifinalidad_resumen*.csv`). Ancho relativo en B (diario | media de B), percentiles 5-95 % de los aceptables:
- 2000 juegos (61 aceptables): q 0.36 | 0.22, ET 0.27 | 0.26, SM 1.40 | 1.39.
- 200 000 juegos (5069 aceptables): q 0.38 | 0.22, ET 0.27 | 0.25, SM 1.40 | 1.40.
Con 5-95 % las dos muestras dan casi el mismo ancho (el min-max crecia con el tamano de la muestra). SM es la mas ancha
(como esperaba Juan); la mas angosta es ET dia a dia, y q y ET quedan casi iguales en la media de B. Rotulo: "envolvente
5-95 % de juegos aceptables", no intervalo de confianza.

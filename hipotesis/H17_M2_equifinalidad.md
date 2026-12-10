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

# H24: intervalo de prediccion del 95 % de M2 con Nash (Montecarlo con cobertura verificada)

Juan cierra la hipotesis (2026-12-13, 7:13 p. m., hora de Colombia): "Las 3, hipotesis final".

Texto de Juan tal cual (2026-12-13, 7:06 a 7:13 p. m.), escrito antes de correr. Las preguntas de Claude fueron
socraticas (hilo "Calcular intervalo de prediccion Montecarlo"); los datos que Claude le recordo ya eran conocidos
(M2 con Nash en B: NSE 0.66, logNSE 0.69, picos 0.56 del observado).

Fecha y autor: 2026-12-13, Juan Pablo Gomez.

Metodo (propuesto por Claude, pedido por Juan, `codigo/40_intervalo_prediccion_m2_nash.py`): error del modelo en log,
ln(q_obs + 0.1) - ln(q_sim + 0.1), con AR(1) ajustado en el bloque A (1999-2010) con el juego optimo de M2 con Nash;
incertidumbre de parametros por hipercubo latino de los 8 parametros (semilla 42, 20 000 juegos, aceptables con NSE en
A a menos de 0.06 del optimo, como H17); Montecarlo de 2000 miembros (juego aceptable al azar + serie de error AR(1));
intervalo = percentiles 2.5-97.5 dia a dia; cobertura = fraccion de dias del bloque B (2011-2022) con q observado dentro.

Que espero y en que direccion:
- Cobertura: "No veo por qué no se paracerían, espero cobertura cerca de 95%" (los errores de 1999-2010 y 2011-2022).
- Donde falla: "Tocaría que se esquivoque menos en el estiaje, además es lo que hemos observado anteriormente. Espero
  que el caudal observado se sagla mas de la banda en los picos, por encima"
- Que pesa mas en el ancho (parametros o error del modelo y los datos): "Creo que ningun modelo podría igualarlo"
  (ningun juego de parametros aceptable arregla una crecida en la que el modelo da la mitad del caudal observado).

Por que (mecanismo fisico): "la razón por la que los modelos no podrán simular bien los picos es porque toman un valor
de p promediado de toda la cuenca y de todo el día, por lo que no ven los picos más locales"

Que resultado me haria cambiar de idea: "Las 3" (ideas de Claude):
1. Cobertura en B fuera de 90-98 %.
2. Que en el 10 % de dias mas altos el observado NO quede mas veces por encima de la banda que en el 10 % mas bajo.
3. Que la banda de solo parametros sea mas de la mitad del ancho de la banda total.

## Resultado contra la hipotesis (agregado 2026-12-13, DESPUES de correr; el texto de arriba no cambia)

Fuente: `codigo/40_intervalo_prediccion_m2_nash.py`, `resultados/m2/ip_*.csv`, `figuras/ip_m2_nash_B.png`.
20 000 juegos LHS (semilla 42), 17 101 con k2 < k1, 378 aceptables (NSE en A >= 0.636 - 0.06 = 0.576). Modelo del error
en A: mu = 0.006, phi = 0.69, sigma_eta = 0.227 (en ln), desviacion estacionaria 0.31 (~ +-31 % en un sigma).

Veredicto: la hipotesis se sostiene; ninguno de los tres criterios de cambio se cumple.
- Cobertura en B: 95.7 % de 4067 dias (2.6 % por encima, 1.7 % por debajo). Dentro de 90-98 % (criterio 1 no se cumple).
  Con innovaciones remuestreadas de A (sin suponer normalidad): 95.8 %. En A (donde se ajusto el error): 96.4 %.
- Donde falla: en el 10 % de dias mas altos la cobertura baja a 86.7 % y el observado queda por encima en 13.3 % de los
  dias (0 % por debajo); en el 10 % mas bajo cobertura 96.1 %, por encima 0.2 % (criterio 2 no se cumple).
- Que pesa mas: el ancho medio de la banda de solo parametros (0.44 veces la mediana) es 30 % del ancho total (1.46);
  sola, esa banda cubre 56.6 % de los dias de B y 34.6 % de los picos (criterio 3 no se cumple). El error del modelo y
  de los datos domina.

Limites: las innovaciones tienen colas mas pesadas que una normal (curtosis en exceso 2.3, asimetria 0.6) y algo de
autocorrelacion residual (-0.18); el bootstrap da la misma cobertura. El error se ajusto con el juego optimo y se sumo a
juegos aceptables, asi que la incertidumbre de parametros puede contarse en parte dos veces; con la banda de parametros
en 30 % del ancho, ese efecto es pequeno y no se puede separar del ruido de muestreo (ver abajo). La cobertura global
esta verificada; la condicional en picos (86.7 %) no llega al 95 %.

Auditoria 3B.3 (2026-12-13, sesion distinta de la que programo; pruebas IP en `codigo/24_auditoria_3B3.py`): las cifras
se reproducen bit a bit con semilla 42. Correcciones: (1) la autocorrelacion de las innovaciones se calculaba emparejando
por posicion a traves de los huecos de q observado; por fecha da -0.18 (antes -0.16); no cambia la banda ni la cobertura.
(2) Antes se decia que la banda era "algo conservadora" por contar dos veces los parametros; no esta demostrado: los dias
seguidos no son independientes y la cobertura cambia mucho de un ano a otro en B (89.3 % en 2022 a 99.7 % en 2018; 2012-2015
y 2022, entre 89 y 93 %). Remuestreando anos completos, el rango de la cobertura global es 93.9-97.4 %, que contiene el
95 % nominal: 95.7 % es compatible con 95 %, ni mejor ni peor.

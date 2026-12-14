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

# H16: sensibilidad de M2 (V1 calibrado, sin recalibrar) y comparacion con M1 a P y ETp (enunciado 6.2)

Juan revisa el texto completo y cierra la hipotesis (2026-12-09, 8:34 a. m.): "Sure".

Texto de Juan tal cual (2026-12-08, 5:33 p. m., a 2026-12-09, 8:32 a. m., hora de Colombia), escrito antes de correr
la sensibilidad. Las preguntas y explicaciones de Claude estan en `informe/textos_juan/H16_sensibilidad_borrador_respuestas.md`.

Fecha y autor: 2026-12-08 y 2026-12-09, Juan Pablo Gomez.

Experimentos (enunciado 6.2): P y ETp +-10 % y +-20 %; FC +-25 % y +-50 %; PERC, k1 y k2 +-50 %; SM inicial 10, 50 y
90 % de FC en un evento controlado. Se reportan q medio, Q5, Q95, ET real, almacenamiento y la elasticidad
(dq/q)/(dP/P). M1 se compara al menos en P y ETp.

Que espero y en que direccion:
- P +10 %: "q sube más, creo que la elasticidad es mayor a 1"
  Por que: "La elasticidad sería mayor que 1 porque ya ET está limitada por energía, por lo que introducir más agua no
  aumentaría la ET, y entonces como q = P-ET y la ET no aumenta al introducir más agua, q aumentaría más de 10%"
- ETp +10 %: "No se evapora 10% más, el efecto es menor porque la E es una fracción de la ETp"
- Almacenamiento que siente primero el cambio de P: "U" (la lluvia entra primero a SM, pero U es el que mas cambia en
  proporcion; confirmado por Juan: "Es eso bro").
- FC -50 %: "Creo que cambiaría más Q5, y la ET bajaría porque habría menos agua disponible en momentos secos"
- k1 y k2: "k1 mueve más los picos y k2 mueve más el flujo base"
- SM inicial: "SM inicial en 90% da más caudal en el caso de una tormenta porque SM está casi lleno, y como está casi
  lleno entonces no puede almacenar mucha más agua, por lo tanto más agua se irá en q"
- M1 contra M2: "En M1 toda el agua almacenada está disponible para ET, mientras que en M2 solo el agua de SM puede irse
  en ET. Por lo tanto creo que M1 podría suavizar la subida de P aumentando más ET. M2 también puede hacer eso pero como
  solo una fracción de su agua almacenada puede evaporarse, creo que tiene menos capacidad de suavizarlo"
  (reemplaza una primera version en sentido contrario; ver el archivo de respuestas).

Que resultado me haria cambiar de idea (Juan escoge las ideas 1, 2 y 3 que le dio Claude):
1. Si la elasticidad de q a P sale menor o igual a 1.
2. Si q cambia igual o mas con ETp +-10 % que con P +-10 %.
3. Si con FC -50 % cambia mas Q95 que Q5, o si la ET sube.

## Resultado contra la hipotesis (agregado 2026-12-09, DESPUES de correr; el texto de arriba no cambia)

Fuente: hilo de M2, rama claude/project-thread-z3crla, commit 7664b2a (`codigo/19_sensibilidad_m2.py`,
`resultados/m2/sensibilidad_*.csv`, `resultados/m1/sensibilidad_m1.csv`). Ojo con la convencion: en la hipotesis Q5 y
Q95 son caudales de excedencia (Q5 = caudal alto, Q95 = caudal bajo), como se le explico a Juan; en los CSV del script 19
Q5 y Q95 son percentiles (Q5 = caudal bajo, Q95 = caudal alto). Abajo se dice "caudal alto" y "caudal bajo".

Veredicto: se cumple el criterio 3 (FC); los criterios 1 y 2 no se cumplen.
- Elasticidad de q a P mayor que 1: si, 1.43 a 1.51 (P +10 % da q +14.9 %). Criterio 1 no se cumple.
- ETp +10 % con efecto menor: si. ET real +6.0 % y q -4.5 %; P +10 % mueve q unas 3 veces mas. Criterio 2 no se cumple.
- U cambia mas en proporcion: si. Con P +10 %: U +41.8 %, L +5.9 %, SM +3.5 %.
- FC -50 % cambia mas el caudal alto: no. Caudal bajo -10.5 %, caudal alto +4.8 %. La ET baja, como se esperaba, pero
  muy poco (-0.8 %). Se cumple el criterio 3: cambia mas el caudal bajo.
- k2 mueve el flujo base: si. k2 x 0.5: caudal bajo +27.9 %, caudal alto -2.3 %.
- k1 mueve los picos: si. k1 x 0.5: caudal alto -7.2 %, caudal bajo +2.6 % (corregido 2026-12-09: la primera version
  de esta seccion tenia los dos al reves). El caudal alto es el percentil 95 diario, no los picos de tormenta. PERC x 0.5: caudal bajo -9.4 %, L -38.6 %. q medio no cambia con k1 ni k2.
- SM inicial 90 % da mas caudal: si. Evento de 30 dias desde 2011-04-07 (P 442 mm): pico 4.56, 10.75 y 17.45 mm/dia y
  volumen 104, 224 y 366 mm con SM inicial de 10, 50 y 90 % de FC. El mecanismo no es el rebose (X = 0): es que la
  fraccion de lluvia que va a U, R = P (SM/FC)^beta, crece con SM. Es una sola ventana, la de mayor P en 5 dias.
- M1 menos sensible a P que M2: si. Elasticidad de M1 1.27 a 1.40 (M2 1.43 a 1.51); con P +10 % la ET de M1 sube 4.4 %
  y la de M2 3.4 %. Con ETp +10 %: q -5.0 % en M1 y -4.5 % en M2.

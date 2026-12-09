# H16: sensibilidad de M2 (V1 calibrado, sin recalibrar) y comparacion con M1 a P y ETp (enunciado 6.2)

ESTADO: BORRADOR, falta que Juan la cierre ("hipotesis final"). No autoriza correr nada.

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

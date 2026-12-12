# H18 (firmas hidrologicas, seccion 6.1): respuestas de Juan (tal cual)

Observado contra M1 V1, M2 V1 y M2 con Nash; validacion 2011-2022. Convencion: Q5 = caudal ALTO (excedido el 5 % del tiempo), Q95 = caudal BAJO.

## Picos y curva de duracion (2026-12-11, 5:29 p. m., hora de Colombia)

Preguntas guia de Claude: (1) peso del error de un pico en el NSE; (2) que le pasa a un aguacero de 2 h al promediarlo en el dia y en la cuenca, y al pico que puede sacar el modelo; (3) si un tanque que suelta 1/14 por dia puede hacer un pico agudo.

1. "Pesa muchisimo m[as el error en el pico porque eleva el error al cuadrado"
2. "No entiendo, o sea queda m[as suave que donde cayo pero no entiendo lo del modelo"
3. "I guess it cant"

Respuesta: "LLos picos quedarán por debajo pero por muy poco, esto es porque al calibrar con NSE intenta ajustarse muy bien a los picos
En cambio los caudales bajos serán mucho menos precisos en terminos relativos, ya que al calibrar con NSE los errores pequeños casi no pesan nada. Es posible que quede un poco más alto en momentos porque la velocidad a la que se vacía el tanque es casi constante"

## Aclaracion de la pregunta 2 (2026-12-11)

Juan (5:42 p. m.): "2: eso es como asumiendo que la P se está tomando en un punto unico?"

Claude aclara: es el promedio diario de toda la cuenca, no un punto; ejemplo de 60 mm en 2 h sobre un tercio de la cuenca, que el modelo ve como 20 mm en 24 h.

Juan (5:44 p. m.): "Aaaah okei, entonces el modelo no puede predecir los picos más altos porque solo recibe el promedio del dia de toda la cuenca, por lo que eventos extremos cortos por ejemplo no se pueden reproducir"

## Respuestas de Juan (2026-12-11, 5:53 p. m.), tal cual

Picos: "Creo que aunque el NSE los empuja hacia arriba deben quedar por debajo y deben verse más anchos además, porque solo consideran un dato de P promediado en tiempo y espacio."

b. "Fallan los meses en los que más agua hay, que es un mes después del mes de mayor P (busca la cifra exacta en T1). Creo que fallarán menos en meses secos porque los tanques hacen los modelos resilientes a esas condiciones"

c. "M2 puede con sus dos tanques L y U, U se encarga de la descarga rápida y L de la lenta. Creo que el filtro daría un BFI más cercano a 0.59"

d. "no hay d?" (Claude: los maximos diarios ya quedaron en la respuesta de picos.)

e. "Si los meses secos el modelo mostrara fallas de una magnitud parecida a la de los meses humedos, y si el BFI en M2 fuera anormalmente alto"

Dato pedido por Juan en b (Claude, del caudal observado de la estacion 24027010, 1998-2022; la tabla mensual de la T1 no esta en este repo): P media maxima en abril (9.19 mm/dia) y octubre (9.06); q medio maximo en mayo (5.12) y noviembre (5.56). El rio va un mes detras de la lluvia.

## Cierre (2026-12-11, 6:14 p. m.)

Juan, sobre la cifra de BFI "anormalmente alto" en M2: "Más de 0.7. Hipotesis final"

## Interpretacion de enero y septiembre (2026-12-12, 5:40 p. m.), tal cual

Preguntas guia de Claude (cifras de M2 V1, 2011-2022): en enero el 95 % del q de M2 sale del tanque lento L y M2 se
vacia mas rapido que el rio (retiene 93 % por dia contra 95 %; mitad del agua en ~9 dias contra ~13); en septiembre
SM de M2 se mueve solo entre 460 y 545 mm en todo el ano, con FC en el tope de 800 mm (D-M2a).

1. (cuanta agua le queda al modelo para enero) "Le queeda menos"
2. (que parte de la cuenca real guarda agua mas tiempo que L) "No s[e"
3. (las primeras lluvias despues de junio-agosto) "Se van a humedad del suelo"
4. (que hace el suelo de M2 con esas lluvias) "No se las esta chupando y si deberia estarselas chupando entonces da q mas altos en septiembre"

Claude, para la 2: geologia de la T1 (39 % shales con yeso, cherts, calizas y arenitas; 16 % cuarzoarenitas;
metamorficas fracturadas) y si a M2 le faltaria un tercer tanque mas lento que L.

Juan (2026-12-12, 5:42 p. m.): "Las cuarzoarenitas y las metamorficas fracturadas
Si, supongo que se podr[ia adicionar un tercer tanque mas lento que represente la humedad en la roca"

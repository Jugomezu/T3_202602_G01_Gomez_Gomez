# H18: firmas hidrologicas (seccion 6.1), observado contra M1 V1, M2 V1 y M2 con Nash

Fecha y autor: 2026-12-11, Juan Pablo Gomez. Textos tal cual; el dialogo completo esta en
`informe/textos_juan/H18_firmas_borrador_respuestas.md`. Periodo: validacion 2011-2022, solo dias con Q observado.
Convencion: Q5 = caudal alto (excedido el 5 % del tiempo), Q95 = caudal bajo.

Que espero y en que direccion:
- Picos y maximos diarios: "Creo que aunque el NSE los empuja hacia arriba deben quedar por debajo y deben verse más
  anchos además, porque solo consideran un dato de P promediado en tiempo y espacio."
- Caudales bajos: "los caudales bajos serán mucho menos precisos en terminos relativos, ya que al calibrar con NSE los
  errores pequeños casi no pesan nada. Es posible que quede un poco más alto en momentos porque la velocidad a la que
  se vacía el tanque es casi constante"
- Ciclo mensual: "Fallan los meses en los que más agua hay, que es un mes después del mes de mayor P [...]. Creo que
  fallarán menos en meses secos porque los tanques hacen los modelos resilientes a esas condiciones"
- Recesiones y flujo base: "M2 puede con sus dos tanques L y U, U se encarga de la descarga rápida y L de la lenta.
  Creo que el filtro daría un BFI más cercano a 0.59"

Por que (mecanismo fisico):
- "el modelo no puede predecir los picos más altos porque solo recibe el promedio del dia de toda la cuenca, por lo
  que eventos extremos cortos por ejemplo no se pueden reproducir"
- NSE: "Pesa muchisimo m[as el error en el pico porque eleva el error al cuadrado"

Que resultado me haria cambiar de idea:
"Si los meses secos el modelo mostrara fallas de una magnitud parecida a la de los meses humedos, y si el BFI en M2
fuera anormalmente alto" — umbral de Juan: "Más de 0.7".

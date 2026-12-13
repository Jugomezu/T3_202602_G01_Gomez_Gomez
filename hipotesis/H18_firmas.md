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

## Resultado (2026-12-11, corrida despues de «hipotesis final»; `codigo/26_firmas_hidrologicas.py`)

Validacion 2011-2022, solo dias con Q observado. Tablas en `resultados/firmas/`, figuras `figuras/firmas_*.png`.

| Firma | Observado | M1 V1 | M2 V1 | M2 Nash |
|---|---|---|---|---|
| Q5, alto (mm/dia) | 8.43 | 7.87 (-7 %) | 7.24 (-14 %) | 7.36 (-13 %) |
| Q50 (mm/dia) | 2.70 | 3.19 (+18 %) | 3.07 (+14 %) | 3.00 (+11 %) |
| Q95, bajo (mm/dia) | 1.20 | 0.94 (-22 %) | 1.09 (-9 %) | 1.03 (-14 %) |
| Maximo anual, mediana (mm/dia) | 15.2 | 9.4 (-38 %) | 9.9 (-35 %) | 11.0 (-27 %) |
| C = q/P | 0.565 | 0.602 | 0.570 | 0.563 |
| k de recesion, mediana de q(t+1)/q(t) | 0.950 | 0.908 | 0.926 | 0.927 |
| BFI filtro Lyne-Hollick | 0.593 | 0.611 | 0.645 | 0.639 |
| Tanque lento / q del modelo | - | - | 0.751 | 0.790 |

Contraste con la prediccion:
- Picos por debajo: SE CUMPLE. Los tres modelos quedan por debajo del maximo diario observado en los 12 anos
  (simulado/observado 0.45-0.95); la mediana del maximo anual queda 27-38 % abajo y Q5 7-14 % abajo. La cascada de Nash
  es la que menos se queda corta. "Mas anchos": se ve en los hidrogramas (2011 y 2015), no se midio con una cifra.
- Caudales bajos: el error relativo de Q95 (9-22 %) es mayor que el de Q5 en M1 y parecido en M2, pero la direccion
  NO se cumple: Q95 queda por DEBAJO del observado en los tres modelos, no por encima. Los caudales medios (Q50) si
  quedan por encima (+11 a +18 %).
- Ciclo mensual: NO SE CUMPLE. En los meses de mas caudal (mayo y noviembre) M2 falla poco (+2/+3 % y -7/-8 %; M1 +17 %
  y +1 %). Los errores mas grandes estan en enero (-18 a -26 %), septiembre (+22 a +26 %), junio-agosto (+5 a +18 %) y
  diciembre (-10 a -13 %). En mm/dia pasa lo mismo: M2 V1 enero -0.35 y septiembre +0.60 contra mayo +0.12.
  Se cumple la primera condicion de cambio de idea: los meses secos fallan tanto o mas que los humedos.
- Recesiones: M2 tiene dos velocidades (k1 0.19 y k2 0.08 por dia), pero en la mediana los tres modelos se vacian mas
  rapido que el rio (0.908-0.927 contra 0.950 por dia); M2 queda mas cerca que M1. Ojo: el observado tiene 410 dias en
  tramos de recesion de 5 o mas dias y los modelos ~940, porque el ruido diario del observado corta los tramos.
- BFI: SE CUMPLE con el filtro. Aplicado al caudal de M2 da 0.645 (V1) y 0.639 (Nash), mas cerca de 0.59 que de 0.75 y
  por debajo del umbral de 0.7 de Juan. Pero la parte que M2 manda por su tanque lento es 0.75-0.79, por encima de 0.7:
  si "BFI en M2" se lee como la division interna del modelo, se cumple la segunda condicion de cambio de idea. El filtro
  y los tanques de M2 no separan el mismo "flujo lento".

## Interpretacion de Juan (2026-12-12), tal cual

Dialogo completo en `informe/textos_juan/H18_firmas_borrador_respuestas.md`.
- Enero (M2 da menos que el rio): "Le queeda menos"; lo que guarda agua mas tiempo: "Las cuarzoarenitas y las
  metamorficas fracturadas. Si, supongo que se podr[ia adicionar un tercer tanque mas lento que represente la humedad
  en la roca"
- Septiembre (M2 da mas que el rio): las primeras lluvias "Se van a humedad del suelo"; en M2 "No se las esta chupando
  y si deberia estarselas chupando entonces da q mas altos en septiembre"

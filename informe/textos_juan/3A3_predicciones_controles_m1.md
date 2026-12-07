# 3A.3: predicciones de Juan antes de mover los controles de M1

Texto de Juan tal cual (2026-12-07, 2:52 p. m., hora de Colombia), con commit ANTES de verificar en la hoja.
Caso base (tormenta del Lab 1): 50 mm el dia 1, S0 = 0, ETp = 2 mm/dia, k = 0.2, Sc = 100 mm. Cada cambio se aplica
solo, sobre el caso base. Pregunta: que pasa con el pico de q del dia 1, la velocidad de la recesion, E y S.

Cambio 1 (k de 0.2 a 0.4):
"Si aumenta k, se duplica q y S(t) se reduciría en lo que aumente q. Las otras variables no cambiarían."

Cambio 2 (Sc de 100 a 20 mm):
"Si Sc se reduce de 100 a 20mm, se reduce la E siempre que la E no se vea limitada por W. Además esto aumentaría q
porque se resta menos E. Y mientras k sea menor que 1, S(t) disminuiría"

Cambio 3 (ETp de 2 a 6 mm/dia):
"Al triplicar ETp, la E aumentaría siempre y cuando haya suficiente W en la cuenca, en caso de que no, la E no se
vería afectada. 
En caso de que la E si se viera afectada, q disminuiría y, de nuevo, si k es menor que 1, S(t) disminuiría."

Cambio 4 (S0 de 0 a 100 mm):
"Si el suelo está humedo del día anterior, W aumentaría, y con eso (mientras la cuenca no se vea limitada por agua
[W<ETp*min(1, W/Sc)]), aumentaría q y, mientras k<1, S(t) disminuiría"

## Verificacion (Juan, en `auditoria/traza_m1_controles.xlsx`)

Cambio 1 (Juan, 2026-12-07, 2:59 p. m., texto tal cual):
"Al día 15, W disminuyó mucho, tal vez porque cada día había menos agua almacenada. E disminuyó en varios ordenes de
magnitud (de 0.033 a 0.0006) posiblemente debido a la disminución de W. q disminuyó en el largo plazo aunque en el
primer día haya aumentado como yo predije, esto se debe también a la disminución de W porque hay menos S.

Con este cambio lo que le sucede a la cuenca es que se vuelve más sensible a tormentas, reaccionando de manera más
agresiva, pero almacena poco entonces cuando no hay tormenta es más bien seca."

Pregunta de seguimiento (Claude): comparar q total y E total entre base y k = 0.4.
Juan (2026-12-07, 3:02 p. m.): "La cuenca libera casi la misma cantidad de agua (q total) en ambos casos, pero
evapora casi la mitad (E total), esto se debe a que cuando hay poca agua, E=W, y por lo tanto evapora menos de lo que
permitiría la ETp" (Juan pidio quitar "más" de "libera más casi", 3:03 p. m.)
Correccion de Juan tras revisar el dia 10 (E no es igual a W; 3:03 p. m.): "W/Sc es este termino"

Cambio 2: _pendiente_

Cambio 3: _pendiente_

Cambio 4: _pendiente_

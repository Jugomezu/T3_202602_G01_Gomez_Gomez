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

Pregunta de seguimiento (Claude): de donde salen los ~3 mm extra de q total.
Juan (2026-12-07, 3:06 p. m.): "La diferencia en q se encuentra en 2 partes: lo primero es que con el cambio se evaporan
más o menos 2mm menos, y lo otro es que en el caso inicial se almacena un poco más de 1mm de agua, pero on el cambio se
almacena mucho menos de 1mm. Sumando esas dos diferencias podemos ubicar los caso 3mm que sobran en q al aplicar el
cambio 1"
(Chequeo de la hoja: q total 44.19 -> 47.56 mm (+3.37); E total 4.51 -> 2.43 (-2.08); S final 1.30 -> 0.02 (-1.28);
2.08 + 1.28 = 3.36 mm, cierra con redondeo.)

Cambio 2 (Juan, 2026-12-07, 3:10 p. m., texto tal cual):
"Con el cambio 2 (disminuir Sc) se puede ver que, como no cambia k, el pico de q es casi el mismo. También se ve que E
aumenta mucho, esto se debe al término W/Sc en la E, que aumenta al disminuir la Sc y por lo tanto aumenta la E.

Como aumenta la E también se ve una disminución en q, con casi 8mm menos en total. Y se almacena menos porque mucha del
agua que se almacena originalmente se evapora en este caso"
(Chequeo de la hoja: pico de q 9.8 -> 9.6 mm; q total 44.19 -> 36.10; E total 4.51 -> 13.48; S final 1.30 -> 0.42;
con Sc = 20, E = ETp los dias 1 a 4.)
Prediccion vs resultado (Juan, 2026-12-07, 3:47 p. m., despues de la explicacion de Claude sobre el papel de Sc):
"Predije que con la disminución de Sc bajaría la E, esto porque leí Sc como un almacenamiento, pero realmente Sc es el
umbral que se necesita para que se evapor todo el etp" ("aumento" cambiado a "disminución" a pedido de Juan, 3:50 p. m.)

Cambio 3 (Juan, 2026-12-07, 3:54 p. m., texto tal cual):
"En este caso todas las prediccione estuvieron correctas, E aumentó bastante y q disminuyó. También S disminuyó"
(Chequeo de la hoja: pico de q 9.8 -> 9.4 mm; q total 44.19 -> 37.38; E total 4.51 -> 11.93; S final 1.30 -> 0.70;
E dia 1 = 3.0 mm, no 6: W/Sc = 0.5.)
Pregunta de seguimiento (Claude): por que E subio todos los dias si nunca hubo agua para evaporar a tope.
Juan (2026-12-07, 4:00 p. m.): "ETp·W/Sc. En este termino W también limita la E"
Complemento redactado por Claude a pedido de Juan (4:01 p. m.), aprobado por Juan (4:01 p. m.): W limita, pero ETp multiplica: con el mismo
W, triplicar ETp triplica E aunque la cuenca este limitada por agua. E solo quedaria igual si E = W (el tanque se
vaciaria entero ese dia), y con Sc = 100 mm y ETp = 6 mm/dia eso nunca pasa.

Cambio 4 (Juan, 2026-12-07, 4:05 p. m., texto tal cual):
"Cambio 4: Lo más notorio es que el pico de q es el más alto de todos por mucho, esto se debe a que el primer día se
liberó ese caudal que estaba almacenado y hubo una crecida muy importante. q total además aumentó mucho, porque se
adicionó esa agua que estaba almacenada. Todo esto está de acuerdo con mis predicciones, en lo que me equivoqué fue que
s(t) de hecho aumentó, ĺo cual en retrospectiva parece obvio."
(Chequeo de la hoja: pico de q 9.8 -> 29.6 mm; q total 44.19 -> 133.81; E total 4.51 -> 12.26 (E = ETp los dias 1 y 2);
S final 1.30 -> 3.94.)
Agregado de Juan (2026-12-07, 4:07 p. m.): "E también aumenta, también por la cantidad de agua que inyecta al sistema este
almacenamiento inicial, supongo que si se corriera mucho más tiempo la diferencia entre este caso y la base sería
insignificante"

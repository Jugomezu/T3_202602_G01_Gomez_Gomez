# H21: Diagnostico espacial (Actividad 4), dinamica de almacenamientos en 3 episodios y firmas hidrologicas (F8)
Fecha y autor: 2026-12-12, Andrea Gomez Mahecha

Que espero y en que direccion:
1. **Actividad 4 (produccion espacial por unidad):** espero que las unidades con mayor lluvia areal (`24027070_int` Merida intermedio, `24027060` Monchia y `24027040` Mogoticos, con 2 500-2 534 mm/ano) presenten el mayor rendimiento especifico (mm/ano y L/s/km2), aportando proporcionalmente mas caudal por km2 que `24027010_int` y `24027030` Pienta. En M4b, las unidades con mayor bosque/paramo y mayor AWC (`24027030` Pienta y `24027050` Taquiza, `LP_i = 0.56`, `FC_i = 217-233 mm`) tendran mayor evapotranspiracion $E_i$ y menor fraccion de exceso rapido que las intercuencas agropecuarias.
2. **Dinamica de almacenamientos ($SM$, $U$, $L$) en los 3 episodios (`D-F8E`):**
   - **Humedo (`2022-10-01` a `2022-12-29`):** $SM$ permanecera alto ($SM/FC > 0.75$), sosteniendo pulsos continuos en $U$ y recarga maxima en $L$. En `M4b_V1` ($FC_i \approx 215$ mm), $SM$ alcanzara $FC_i$ generando exceso por saturacion $X$ frecuente, mientras que en `M2_NASH` y `M4a_NASH` ($FC = 505.6$ mm) el suelo amortiguara las tormentas sin saturarse por completo.
   - **Seco (`2015-12-14` a `2016-03-12`):** $U$ caera practicamente a 0 mm, $SM$ descendera de forma sostenida por $ET$ y el caudal quedara gobernado por el vaciamiento de $L$; en `M4b_V1` el agotamiento de $SM$ y $L$ sera mas rapido y severo que en `M4a_NASH`.
   - **Transicion (`2017-10-24` a `2018-01-21`):** se observara la carga conjunta de $SM$, $U$ y $L$ durante las lluvias de octubre-noviembre seguida de la recesion escalonada ($U$ primero, luego $L$ y $SM$) en diciembre-enero.
3. **Firmas hidrologicas simuladas vs observadas:**
   - Espero que `M2_NASH` y `M4a_NASH` reproduzcan bien el coeficiente de escorrentia $Q/P$ (cercano al observado `0.545`), pero **sobreestimen el BFI** frente al observado (`0.597` Lyne-Hollick) y **subestimen $Q_{95}/Q_5$ (`6.96`) y la pendiente $S_{\text{FDC}}$ (`1.62`)** por la alta percolacion calibrada (`PERC = 4.38 mm/d`, que envia ~76-79 % del flujo a $L$) y la atenuacion de picos.
   - `M4b_V1` (menor $FC_i$) aumentara $Q_{95}/Q_5$ y $S_{\text{FDC}}$, acercandose mejor a los caudales altos pero subestimando $Q_5$ (cola seca). `M1_V1` (un solo tanque lineal) mostrara una FDC mas plana en extremos y menor separacion entre respuesta rapida y lenta.

Por que (mecanismo fisico):
1. Con `PERC` alto en M2/M4a (~4.4 mm/d), casi toda la recarga diaria pasa por el tanque lento $L$ (`k2 = 0.082/d`, tiempo de residencia ~12 dias), suavizando la varianza diaria y elevando el BFI.
2. En M4b, reducir $FC_i$ de 506-800 mm a ~192-233 mm disminuye la capacidad de retencion del suelo, por lo que $SM_i$ se llena y vacia con mayor amplitud estacional, amplificando los picos humedos y secando antes el estiaje.

Que resultado me haria cambiar de idea:
1. Que `M2_NASH` o `M4a_NASH` obtengan un BFI (bajo el mismo filtro Lyne-Hollick) inferior al observado (`0.597`) o un cociente $Q_{95}/Q_5 > 7.0$.
2. Que en el episodio seco (`2015-2016`), `M4b_V1` mantenga almacenamientos $L$ mayores o caudales minimos mas altos que `M4a_NASH`.

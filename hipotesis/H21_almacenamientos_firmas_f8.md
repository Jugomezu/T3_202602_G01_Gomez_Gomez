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

## Contraste con los resultados (2026-12-12)
1. **Actividad 4 (confirmada):** las unidades con mayor lluvia areal (`24027060` Monchia 46.34 L/s/km2, `24027040` Mogoticos 46.17 L/s/km2 y `24027070_int` Merida int. 45.94 L/s/km2 en `M4a_NASH`) tienen el mayor rendimiento especifico, frente a `24027010_int` (38.57 L/s/km2) y `24027030` Pienta (39.76 L/s/km2). Por area, Pienta y Taquiza generan el 56.1 % del caudal total de San Gil. En `M4b_V1`, Pienta y Taquiza aumentan $E_i$ (+67 a +72 mm/ano) y reducen $SM_{\text{medio}}$ y $q_b/q$.
2. **Almacenamientos en los 3 episodios (confirmada):**
   - En el episodio humedo (`2022`), $U_{\text{med}}$ en `M4b_V1` (`10.28 mm`) duplica al de `M4a_NASH` (`4.33 mm`) y `M2_NASH` (`4.11 mm`) por la menor capacidad $FC_i$.
   - En el episodio seco (`2015-2016`), $U$ cae practicamente a cero (`0.05-0.13 mm`) y `M4b_V1` agota mas $SM$ (`51.2` vs `70.0 mm` min) y $L$ (`2.3` vs `3.5 mm` min), subestimando el caudal medio del estiaje (`0.783` vs `1.137 mm/d` observado).
   - En la transicion (`2017-2018`), `M4a_NASH` (`NSE_ep = 0.500`) y `M2_NASH` (`0.499`) superan a `M4b_V1` (`0.399`) y `M1_V1` (`0.244`).
3. **Firmas hidrologicas (confirmada en BFI y $S_{\text{FDC}}$, matiz en $Q_{95}/Q_5$):**
   - `M2_V1`, `M2_NASH` y `M4a_NASH` reproducen $Q/P$ (`0.566-0.575` vs `0.5734` observado) y sobreestiman el BFI bajo el filtro Lyne-Hollick (`0.643-0.657` vs `0.5971` observado).
   - Como se esperaba, `M2_NASH` y `M4a_NASH` subestiman la pendiente central $S_{\text{FDC}}$ (`1.41-1.43` vs `1.6216`), aunque reproducen bien $Q_{95}/Q_5$ (`6.95-6.99` vs `6.87` observado); en cambio `M4b_V1` dispara $Q_{95}/Q_5$ a `10.19` porque deprime $Q_5$ (`0.740` vs `1.206 mm/d`).

# 3A.5: error detectado y corregido (lluvia diaria de Encino)

Texto redactado por Claude a pedido de Juan (2026-12-07, 4:27 p. m.) con los datos de D-PL1, D-M1b y
`resultados/pluviometros/`. Aprobado por Juan (4:29 p. m.).

Al construir la lluvia diaria de pluviometros encontramos que la estacion Encino (24020040) daba 5 249 mm/ano, casi el
doble de lo que habiamos obtenido en la Tarea 1 con datos mensuales (3 141 mm/ano). Lo detectamos porque la cifra no
cuadraba con la T1 y porque, al comparar mes a mes, la suma de los dias que publica DHIME nunca superaba el total mensual
de DHIME y en la mayoria de los meses lo igualaba: los dias que faltaban eran dias secos que DHIME no publica, y al
promediar solo los dias con dato la lluvia quedaba inflada en un 67 %. Lo corregimos con la regla D-PL1: un dia faltante
vale 0 mm solo si el mes cierra con el total mensual (diferencia de a lo sumo 1 mm) y si ese dia la mediana de las
estaciones vecinas es menor que 1 mm; la segunda condicion la exigio Juan y se cumple en el 100 % de los 4 583 dias
rellenados (verificado con un assert en `codigo/01_pluviometros_diarios.py`). Con la regla, Encino vuelve a 3 141 mm/ano,
como en la T1. Aun corregida, la serie solo tenia 69 % de dias utiles y un total que dependia del relleno, asi que la
sacamos de la lluvia de cuenca (D-M1b); con eso la lluvia de pluviometros de la cuenca bajo de 2 703 a 2 469 mm/ano.

# 3A.5: segundo error corregido (rachas de valores repetidos en los pluviometros)

\borradorIA{Texto redactado por Claude a pedido de Juan (2026-12-07, 4:31 p. m.) con D-PL2,
`resultados/pluviometros/pl_rachas_reemplazadas.csv` y `codigo/01_pluviometros_diarios.py`. Pendiente de aprobacion.}

Al depurar la lluvia diaria de DHIME, el script busco dias con valores sospechosos y encontro 14 rachas de 3 o 4 dias
seguidos con exactamente el mismo valor distinto de cero (45 dias en Coromoro, Mamonal El Hacienda, Pavas Las y Escuela
Agricola Mogotes), por ejemplo 10 mm cuatro dias seguidos en Pavas Las en noviembre de 1999. Que llueva exactamente lo
mismo varios dias seguidos es muy improbable, y casi siempre son numeros redondos (1, 2, 3, 5, 10 o 20 mm); lo
interpretamos como un acumulado de varios dias que el observador repartio en partes iguales, de modo que la lluvia de
cada dia estaba mal aunque el total del mes pudiera estar bien. Lo corregimos con la regla D-PL2 (decidida por Juan):
cada dia de una racha toma el promedio diario de lluvia de su mes en esa estacion. Los aguaceros aislados, en cambio, se
dejaron, porque caben en el total mensual y pueden ser tormentas locales. El reemplazo cambia el total de 15
meses-estacion entre -30 y +17 mm (neto +68 mm en 25 anos) y queda registrado dia por dia en
`pl_rachas_reemplazadas.csv`.

# 3A.5: error detectado y corregido (lluvia diaria de Encino)

\borradorIA{Texto redactado por Claude a pedido de Juan (2026-12-07, 4:27 p. m.) con los datos de D-PL1, D-M1b y
`resultados/pluviometros/`. Pendiente de aprobacion de Juan.}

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

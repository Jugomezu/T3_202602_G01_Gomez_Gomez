# Registro de decisiones

Cada decision con su fecha, quien la tomo y la razon en una o dos frases.

| # | Fecha | Decision | Razon |
|---|---|---|---|
| D0 | 2026-12-04 | Repositorio nuevo y privado solo para la T3 (Jugomezu/T3_202602_G01_Gomez_Gomez). Decide Juan. | El ZIP lleva el `.git` completo y el del repositorio de las tareas 1 y 2 pesa 914 MB; extraer la historia despues reescribiria los commits. |
| D3 | 2026-12-04 | Lluvia de cuenca P = (IMERG + pluviometros)/2; la diferencia es la incertidumbre. | Regla de la T2: ninguno de los dos productos es referencia y su diferencia (12 %) mide la incertidumbre. |
| D5 | 2026-12-04 | Dia local (UTC-5). | La ETo de la T2 ya esta en dia local; IMERG se agrega desde 30 min y el desfase del dia pluviometrico se declara. |
| -- | 2026-12-04 | El DEM ALOS de 12 m no se copia a `datos/`. | 31 MB que irian al `.git` del ZIP; el nucleo no lo usa (M5 quedo fuera). |
| D-PL1 | 2026-12-04 | Aprobada por Juan. Dias que DHIME no publica: valen 0 mm solo si (a) la suma de los dias publicados del mes iguala el total mensual de DHIME (diferencia <= 1 mm) y (b) ese dia la mediana de lo publicado por las demas estaciones es < 1 mm (al menos 3 con dato; condicion de Juan: TODOS los rellenos con vecinas secas). Si no, quedan sin dato. | DHIME omite casi todos los dias secos de Encino, Pueblo Viejo, Valle de San Jose y Charala. En ningun mes los dias suman mas que el total mensual y en la mayoria lo igualan. Sin la regla, Encino parece tener 5249 mm/ano; con ella, 3141, como en la T1. Sin la condicion (b), entre 6 y 14 % de los rellenos caian en dias con vecinas >= 5 mm; con ella, el 100 % de los 4583 rellenos tiene vecinas < 1 mm (`resultados/pluviometros/pl_verificacion_rellenos.csv`, comprobado con assert). Cobertura final: Encino 69 %, Valle de San Jose 83 %, el resto 86-100 %. |
| D-PL2 | 2026-12-04 | _Pendiente de Juan._ 39 dias sospechosos (extremos aislados >= 80 mm con vecinos secos y rachas de 3 o mas dias iguales) se senalan en `resultados/pluviometros/pl_candidatos_revision.csv` pero no se quitan. | Ninguno es un desfase de dia: la correlacion con las demas estaciones es maxima sin desplazar en las 8. Quitar o no es decision de metodo. |
| -- | 2026-12-04 | Se aplican al diario las exclusiones mensuales aprobadas en la T1 (Encino 2016-2018, siete meses en 0 mm). | Ya decididas por Juan el 2026-09-28; el diario hereda la misma serie depurada. |
| D-PL3 | 2026-12-04 | Pueblo Viejo (24020230) queda fuera de la PL de la T3 en todo el periodo. Decide Juan. | Salto de nivel hasta 2004-11 (Pettitt, T1), registro erratico 1983-2004 y solo 56 % de dias utiles en 1998-2022 despues de depurar. La serie cruda se conserva en `datos/`. |

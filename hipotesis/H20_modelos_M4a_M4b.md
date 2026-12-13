# H20: Modelos semidistribuidos M4a (forzantes espaciales) y M4b (parametrizacion a priori con SoilGrids y MapBiomas)
Fecha y autor: 2026-12-12, Andrea Gomez Mahecha

Que espero y en que direccion:
1. **M4a vs M2 agregado:** al distribuir unicamente las forzantes $P_i(t)$ y $ET_{p,i}(t)$ en las 6 unidades disjuntas manteniendo los parametros calibrados homogeneos de M2 (tanto V1 como Nash), espero un cambio leve en el ajuste global en San Gil ($\Delta\text{NSE}$ y $\Delta\text{KGE}$ dentro de $\pm 0.03$), con ligeras diferencias en los picos de tormenta cuando la lluvia se concentra en cabeceras humedas (Pienta/Taquiza) frente a las intercuencas bajas.
2. **M4b (a priori sin calibracion) vs M4a:** al reemplazar $FC$ calibrado de M2 (`800.0 mm` en V1; `505.6 mm` en Nash) por $FC_i = \text{AWC}_i$ de SoilGrids (`191.8-233.3 mm` en 0-200 cm) y diferenciar $LP_i$ segun las coberturas de MapBiomas 2022 por unidad, espero una caida apreciable del desempeno en NSE y logNSE (y una respuesta de flujo rapido mas nerviosa/extrema) respecto a M4a.

Por que (mecanismo fisico):
1. En M4a las forzantes cambian entre unidades (gradiente de $ET_p$ con la altitud y distribucion espacial de lluvia entre subcuencas), pero el exponente $\beta$ calibrado en M2 es moderado (`1.28` en V1; `0.50` en Nash). Al agregar linealmente por area los caudales simulados de las 6 unidades hacia San Gil, las diferencias espaciales de $P_i$ se amortiguan parcialmente a escala diaria.
2. En M4b, $FC_i = \text{AWC}_{200\text{cm}}$ (~215 mm en promedio) es entre **2.3 y 3.7 veces menor** que el $FC$ calibrado de M2 (`506-800 mm`). Al reducirse la capacidad de almacenamiento del tanque de suelo sin recalibrar $\beta$, $PERC$ ni $k_1$, el cociente $SM_i/FC_i$ crece mucho mas rapido durante las lluvias: aumenta la recarga $R_i = P_i(SM_i/FC_i)^\beta$ y aparece exceso por saturacion $X_i$ con mayor frecuencia, amplificando picos rapidos y reduciendo la amortiguacion de estiajes (ademas de revelar si el $FC$ alto de M2 compensaba errores de forzante o representaba almacenamiento profundo mas alla de los 2 m de SoilGrids).

Que resultado me haria cambiar de idea:
1. Que M4a mejore el NSE de validacion B en mas de `+0.05` respecto a M2 agregado, lo cual indicaria que la no linealidad espacial de la lluvia y la $ET_p$ domina la respuesta diaria incluso con parametros homogeneos.
2. Que M4b (sin calibracion extra, con $FC_i = \text{AWC}_{200\text{cm}}$ y $LP_i$ de MapBiomas) iguale o supere a M4a/M2 en NSE y logNSE, lo que demostraria que el $FC$ alto calibrado de M2 era un artefacto de la agregacion espacial y que SoilGrids + MapBiomas capturan directamente la capacidad efectiva del suelo.

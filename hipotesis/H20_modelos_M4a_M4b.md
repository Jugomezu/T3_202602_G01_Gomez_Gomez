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

## Contraste con los resultados (2026-12-12)
1. **M4a vs M2 agregado (confirmada):**
   - Al distribuir $P_i(t)$ y $ET_{p,i}(t)$ en las 6 unidades con parametros homogeneos, el ajuste global en San Gil practicamente no cambia: `M4a_V1` obtiene `NSE B = 0.6492` (`0.6499` en `M2_V1`) y `M4a_NASH` obtiene `NSE B = 0.6640` (`0.6641` en `M2_NASH`; `KGE B = 0.7233` vs `0.7229`; `PBIAS B = +0.17 %` vs `-0.24 %`). El flujo base `qb/q` baja ligeramente (~0.024-0.030) por concentracion espacial de tormentas en unidades humedas.
2. **M4b (a priori sin recalibrar) vs M4a (confirmada en NSE y logNSE, con matiz fisico en KGE):**
   - Como se predijo, `FC_i = AWC_200cm` (`191.8-233.3 mm`) y `LP_i` de MapBiomas (`0.559-0.662`) reducen la amortiguacion del tanque de suelo y degradan tanto **NSE** (`M4b_NASH`: `0.6640 -> 0.5779` en B) como **logNSE** (`M4b_V1`: `0.6749 -> 0.5255` en A, `0.6804 -> 0.6109` en B; `M4b_NASH`: `0.6937 -> 0.5890` en B).
   - En `M4b_NASH`, subir `LP` de `0.340` a `0.56-0.66` reduce `E` de `1 005.6` a `807.4 mm/ano`, generando sobrestimacion de volumen (`PBIAS B = +15.65 %`). En `M4b_V1`, bajar `LP` de `0.751` a `0.56-0.66` eleva `E` a `1 056.4 mm/ano` (`PBIAS B = -4.27 %`).
   - Como hallazgo adicional, el **KGE en B sube** en M4b (`0.7697` en `M4b_V1` y `0.7470` en `M4b_NASH` vs `0.6946` y `0.7233` en M4a) porque la menor capacidad `FC_i` aumenta la variabilidad de los picos acercando la razon de varianzas a 1, aunque a costa de peores recesiones (`logNSE`) y sesgo de volumen.

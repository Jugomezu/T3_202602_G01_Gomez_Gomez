# H22: Calibracion de $\lambda$ en M4b ($FC_i = \lambda \cdot \text{AWC}_i$) y comparacion controlada con `paso_m2` (Actividad 4)
Fecha y autor: 2026-12-12, Andrea Gomez Mahecha

## Que espero y en que direccion

### 1. Calibracion de $\lambda$ global en M4b (`1999-2010`) y contraste en validacion (`2011-2022`)
1. **Valor esperado de $\lambda$:** en `V1` (`1999-2010`), M2 calibro `FC = 800.0 mm`, mientras que el $\text{AWC}_{200\text{cm}}$ promedio ponderado de la cuenca es `214.75 mm` (`191.75 mm` en `24027070_int` hasta `233.27 mm` en `24027030` Pienta). Por ello espero que el factor de escala global calibrado en V1 se ubique alrededor de **$\lambda \approx 3.0\text{–}4.0$** (cercano a $800 / 214.75 \approx 3.73$), llevando $FC_i = \lambda \cdot \text{AWC}_i$ al rango efectivo de `~600–850 mm`.
2. **Desempeno frente a M4a y M4b sin escalar:** con $\lambda$ calibrado en V1, espero que **M4b($\lambda$)** mejore de forma marcada frente a `M4b_V1` sin escalar (`B_NSE = 0.6436`, `B_logNSE = 0.6109`), recuperando la memoria del suelo en estiaje (`B_logNSE` hacia `~0.67–0.69`) y alcanzando un desempeno en validacion B (`2011-2022`) **muy cercano al de `M4a_V1` (`B_NSE = 0.6492`, `B_logNSE = 0.6804`, `B_KGE = 0.6946`)**, posiblemente superandolo ligeramente en `KGE` o `B_NSE` si el gradiente espacial de `LP_i` y `FC_i` aporta informacion util.
3. **Contraste frente a la version homogenea ($FC_{\text{hom}} = \sum (A_i/A) FC_i$):** espero que **la diferencia entre M4b($\lambda$) distribuida y su contraparte homogenea con $FC_{\text{hom}}$ sea pequena (`< 0.01` en NSE, logNSE y KGE)** en San Gil, dado que la variabilidad relativa de $\text{AWC}_i$ entre las 6 unidades es moderada ($\pm 10\,\%$ en torno a `214.75 mm`, CV $\approx 7\,\%$) y la agregacion areal suaviza las diferencias locales.

### 2. Actividad 4 (Seccion 6.0A): comparacion controlada con `paso_m2` y perturbacion individual de `FC` y `PERC`
1. **Andisol profundo de cabecera vs. suelo arcilloso/somero de intercuenca baja:** bajo identica lluvia $P(t)$, $ET_p(t)$ y misma fraccion inicial $SM_0/FC$ (con los demas parametros fijos), el perfil **Andisol profundo de cabecera** (mayor `FC` y mayor `PERC`) producira **picos mas amortiguados, menor varianza diaria de $q$, mayor fraccion de flujo base ($q_b/q$), recesiones mas lentas y mayor evapotranspiracion real $E$** que el **suelo arcilloso/somero de intercuenca baja** (menor `FC` y menor `PERC`).
2. **Perturbacion individual de `FC` (manteniendo `PERC` y demas fijos):** al aumentar `FC`, disminuye la fraccion de saturacion $SM/FC$, por lo que caen la recarga $R$ y el exceso por saturacion $X$; aumenta el agua retenida en $SM$ disponible para $E$, disminuyen los picos de $q_r$ y el coeficiente de escorrentia $Q/P$, y se suaviza la respuesta hidrologica.
3. **Perturbacion individual de `PERC` (manteniendo `FC` y demas fijos):** al aumentar `PERC`, **no cambian $SM$, $E$, $R$ ni $X$** (porque `PERC` opera aguas abajo del tanque de suelo en $U^* = U + R + X$), pero se transfiere flujo directamente de $q_r$ hacia $D \to L \to q_b$, incrementando $q_b/q$ y atenuando los picos rapidos sin alterar de forma apreciable el volumen anual $Q/P$.

## Por que (mecanismo fisico)
1. En M2/HBV, `FC` representa el almacenamiento efectivo de la zona vadosa (suelo + saprolito/epikarst) que controla la no linealidad de la recarga $R = P (SM/FC)^\beta$ y el umbral de saturacion $X$. Los 200 cm de SoilGrids (`~215 mm` de AWC) subestiman el volumen activo de regulacion de la cuenca; multiplicar por $\lambda \approx 3.5$ corrige esa escala manteniendo la proporcion fisica relativa entre unidades.
2. En `paso_m2`, `FC` gobierna simultaneamente la particion lluvia-escorrentia/evaporacion en el tanque superior ($SM$), mientras que `PERC` gobierna exclusivamente la particion rapido-lento ($q_r$ vs. $q_b$) entre los tanques $U$ y $L$.

## Que resultado me haria cambiar de idea
1. Que $\lambda$ optimo en V1 quede fuera del rango `[2.0, 4.5]`, o que `M4b(lambda)` empeore `B_logNSE` o `B_NSE` respecto a `M4b_V1` sin escalar (`0.6109` / `0.6436`).
2. Que la brecha en `B_NSE` o `B_KGE` entre `M4b(lambda)` distribuida y `M4b_hom` ($FC_{\text{hom}}$) supere `0.02`.
3. Que en la comparacion controlada de `paso_m2`, al perturbar `PERC` se alteren $SM$ o $E$, o que al aumentar `FC` aumenten $Q/P$ o los caudales maximos.

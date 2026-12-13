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

## Contraste con los resultados (2026-12-12)

1. **Calibracion de $\lambda$ en V1 y contraste frente a M4a y version homogenea (confirmada en rango y cercania a homogeneo; matiz en valor de $\lambda^*$):**
   - El optimo en V1 (`1999-2010`) fue **$\lambda^* = 2.1578$** (`FC_ponderado = 463.40 mm`), dentro del rango `[2.0, 4.5]` esperado aunque por debajo de `~3.7` porque `LP_i` de MapBiomas (`LP_ponderado = 0.5912 < 0.7509` de `M2_V1`) incrementa la evapotranspiracion (`E = 1085.4` vs `983.5 mm/ano` en `M4a_V1`), por lo que el optimizador requiere menos `FC` para no sobreamortiguar el caudal.
   - En validacion B (`2011-2022`), `M4b_lambda_V1` mejora frente a `M4b_V1_sin_escalar` en `B_NSE` (`0.6436 -> 0.6453`) y especialmente en estiaje `B_logNSE` (`0.6109 -> 0.6801`, igualando practicamente a `M4a_V1` `0.6804`), aunque con `B_KGE = 0.6879` y `B_PBIAS = -6.82 %` por la mayor $E$ asociada a `LP_i`.
   - Frente a la version homogenea (`FC_hom = 463.40 mm`), `M4b_lambda_V1` (`B_NSE = 0.6453`, `B_logNSE = 0.6801`, `B_KGE = 0.6879`) es practicamente indistinguible de `M4b_lambda_hom_FC` (`0.6459`, `0.6810`, `0.6880`) y `M4b_lambda_hom_FCLP` (`0.6461`, `0.6823`, `0.6880`), con diferencias `< 0.0022`, confirmando que el contraste espacial moderado de `AWC_i` ($\pm 10\,\%$) no supera a la agregacion homogenea en San Gil.

2. **Actividad 4 — comparacion controlada con `paso_m2` y perturbacion OAT (confirmada):**
   - **Andisol profundo (`FC=450 mm`, `PERC=4.5 mm/d`) vs. Arcilloso/somero (`FC=190 mm`, `PERC=1.5 mm/d`):** el Andisol produce menor varianza (`CV_q = 0.5376` vs `0.6348`), picos mas amortiguados (`q_max = 14.07` vs `16.47 mm/d`, `q_p95 = 7.399` vs `8.085 mm/d`), mayor fraccion de flujo base (`qb/q = 0.8112` vs `0.3646`), estiaje mas sostenido (`q_p05 = 1.009` vs `0.736 mm/d`), menor cociente `q95/q5` (`7.33` vs `10.99`) y mayor `E` (`987.3` vs `973.3 mm/ano`).
   - **Perturbacion OAT de `FC` (`150 -> 650 mm`, `PERC=3.0`):** `E` sube (`969.6 -> 991.2 mm/ano`), `Q/P` baja (`0.5840 -> 0.5728`), `q_max` cae (`16.93 -> 13.59 mm/d`), `q_p05` sube (`0.769 -> 1.036 mm/d`) y `CV_q` baja (`0.6307 -> 0.5394`).
   - **Perturbacion OAT de `PERC` (`0.5 -> 6.0 mm/d`, `FC=320`):** `SM_medio` (`201.9 mm`), `SM/FC` (`0.6309`) y `E` (`982.1 mm/ano`) permanecen exactamente invariantes; `qb/q` pasa de `0.1325` a `0.8965`, `q_p05` sube de `0.653` a `0.955 mm/d` y `CV_q` baja de `0.6062` a `0.5414`. Todos los balances cierran con residuo maximo `<= 2.15e-13 mm`.


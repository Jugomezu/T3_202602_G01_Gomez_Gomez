# H23: Cierre de balance por episodio y firmas hidrologicas en validacion (2011-2022) — F8
Fecha y autor: 2026-12-12, Andrea Gomez Mahecha

## Que espero y en que direccion

### 1. Balance de masa cerrado en los 3 episodios de F8 (todos dentro de `2011-2022`)
1. **Cierre numerico estricto:** en `M2_NASH`, `M4a_NASH` y `M4b_lambda_V1` ($\lambda^* = 2.1578$), el balance diario integrado en cada ventana de 90 dias,
   $$\text{residuo} = P - E - Q - (\Delta SM + \Delta U + \Delta L + \Delta T),$$
   cerrara con error de redondeo de maquina (`|residuo_mm| < 1e-11 mm`).
2. **Signo y magnitud de $\Delta S$ por episodio:**
   - **Episodio 1 — Humedo (`2022-10-01` a `2022-12-29`):** alta humedad sostenida, con $E$ elevada (`M4b_lambda_V1 > M4a_NASH ~ M2_NASH` por `LP_i` menor) y $\Delta S$ cercano a cero o levemente negativo al descender las lluvias hacia fin de diciembre.
   - **Episodio 2 — Seco (`2015-12-14` a `2016-03-12`):** vaciamiento neto pronunciado de los tres tanques ($\Delta SM < 0$ del orden de `-40` a `-80 mm`, $\Delta U < 0$, $\Delta L < 0$), de forma que $E + Q > P$ y el estiaje se sostiene a expensas del almacenamiento previo.
   - **Episodio 3 — Transicion (`2017-10-24` a `2018-01-21`):** transicion de lluvias de octubre-noviembre hacia recesion de enero, con $|\Delta SM|$ menor que en el estiaje y balance mas equilibrado entre $P$ y $E + Q$.

### 2. Firmas hidrologicas en validacion (`2011-2022`): Observado vs. `M2_NASH`, `M4a_NASH` y `M4b_lambda_V1`
1. **`Q_medio` y `Q/P`:** `M2_NASH` y `M4a_NASH` reproduciran `Q_medio` y `Q/P` dentro de $\pm 2\,\%$ del observado, mientras `M4b_lambda_V1` subestimara `Q_medio` y `Q/P` en torno a `5–8 %` (coherente con `B_PBIAS = -6.82 %`) por la mayor $E$ inducida por `LP_i = 0.5912`.
2. **`BFI` (filtro Lyne-Hollick $\alpha = 0.925$):** los tres modelos **sobreestimaran el BFI** frente al observado (`~0.60`), ubicandose alrededor de `0.64–0.67` en `M2_NASH` y `M4a_NASH`, y ligeramente menor (`~0.62–0.65`) en `M4b_lambda_V1`.
3. **Pendiente de la FDC (`S_FDC` en 33–66 % log) y cuantiles (`Q_P05`, `Q_P50`, `Q_P95`, `Q_max`):** los tres modelos **subestimaran `S_FDC`** y **`Q_max`** respecto al observado por el suavizamiento del almacenamiento agregado, pero `M4b_lambda_V1` mantendra `Q_P05` en un nivel cercano al de `M4a_NASH` (corrigiendo la caida severa de `M4b` sin escalar).
4. **Autocorrelacion lag-1 (`r1`) y constante de recesion:** `M2_NASH` y `M4a_NASH` mostraran **mayor `r1` (`~0.94–0.96`)** que el observado (`~0.88–0.92`) y que `M4b_lambda_V1` (`~0.91–0.93`), porque la cascada de Nash y el mayor `PERC` (`4.38 mm/d`) introducen mayor memoria diaria en el hidrograma.

## Por que (mecanismo fisico)
1. En `paso_m2` y en la cascada de Nash lineal (`transitar`), cada flujo de salida se deduce exactamente de los estados iniciales y finales, garantizando conservacion exacta de masa en cualquier subventana temporal.
2. En validacion (`2011-2022`), `PERC` alto en `M2_NASH`/`M4a_NASH` canaliza ~76–79 % de la recarga hacia `L` (`k2 = 0.082/d`, tiempo de residencia ~12 dias) y el transito de Nash retarda `qr`, lo que eleva simultaneamente el `BFI` y `r1` y aplana la pendiente central `S_FDC`.

## Que resultado me haria cambiar de idea
1. Que algun episodio presente `|residuo_mm| > 1e-9 mm` (falla de cierre de balance).
2. Que `M2_NASH` o `M4a_NASH` obtengan un `BFI` (Lyne-Hollick) o una autocorrelacion `r1` inferiores a los observados en `2011-2022`.
3. Que en el episodio seco (`2015-2016`), $\Delta SM$ o $\Delta(U+L)$ resulten positivos.

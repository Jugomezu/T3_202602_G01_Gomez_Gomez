# Secciones de Andrea Gomez Mahecha: F3, Modulo B, M4a/M4b ($\lambda^*$), Actividad 4 y F8

Documento de sintesis tecnica para el informe final de la Tarea 3 (Hidrologia 2026-02, grupo G01, cuenca del rio Fonce en San Gil `24027010`, $2\,098.85\text{ km}^2$). Todas las simulaciones de M4a, M4b y Actividad 4 reutilizan exactamente `paso_m2` (`codigo/modelo_m2.py`) y cierran el balance diario de masa a precision de maquina ($\le 4.0 \times 10^{-13}\text{ mm}$).

---

## 1. F3: Suelos SoilGrids v2.0 y decision `D9` (profundidad radicular efectiva)

Los perfiles de suelo se extrajeron de **SoilGrids v2.0** (ISRIC, 250 m) en sus 6 profundidades estandar (`0-5`, `5-15`, `15-30`, `30-60`, `60-100` y `100-200 cm`) para las 6 unidades hidrologicas disjuntas (`codigo/29_suelos_awc_unidades.py`, `resultados/suelos/suelos_unidades_fonce.csv` y `resultados/suelos/fig_mapa_unidades_awc.png`).

- **Propiedades dominantes:** suelos franco-arcillosos a arcillosos (`26.1–32.3 %` arena, `34.8–43.1 %` arcilla), baja densidad aparente (`1.078–1.117 g/cm3`) y alto carbono organico (`22.5–32.8 g/kg`, maximo en cabeceras `24027030` Pienta y `24027050` Taquiza), consistente con Andisoles e Inceptisoles andinos.
- **Decision `D9` (profundidad efectiva para $FC_i = \text{AWC}_i$):** se adopto el perfil completo de `200 cm` (`AWC_200 = 191.75–233.27 mm`, promedio ponderado `214.75 mm`), contrastado con `60 cm` (`72.14 mm`) y `100 cm` (`113.74 mm`). Con MapBiomas 2022 (`34.6 %` bosque/plantacion, `13.4 %` paramo/arbustal, `51.5 %` mosaico agropecuario/pastos), los bosques y paramos de cabecera exploran `1.5–2.0 m` de suelo y saprolito.

| Unidad | Nombre | Area ($\text{km}^2$) | Arcilla (%) | $\text{SOC}$ ($\text{g/kg}$) | $\text{AWC}_{60}$ (mm) | $\text{AWC}_{100}$ (mm) | $\text{AWC}_{200}$ (mm) | $\text{LP}_{\text{M4b}}$ |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `24027030` | Nemizaque (Pienta) | 627.72 | 34.79 | 32.21 | 76.16 | 121.19 | 233.27 | 0.5597 |
| `24027050` | Puente Llano (Taquiza) | 606.34 | 36.69 | 32.78 | 72.36 | 114.36 | 217.13 | 0.5592 |
| `24027070_int` | Merida intermedio (Fonce) | 326.16 | 42.27 | 22.64 | 66.45 | 103.51 | 191.75 | 0.6617 |
| `24027040` | Puente Cabra (Mogoticos) | 182.72 | 41.92 | 22.82 | 73.81 | 116.08 | 213.96 | 0.6256 |
| `24027060` | Puente Arco (Monchia) | 164.39 | 41.55 | 25.23 | 69.98 | 110.47 | 206.53 | 0.5765 |
| `24027010_int` | San Gil intermedio (Fonce) | 191.52 | 43.07 | 22.46 | 68.25 | 105.37 | 193.50 | 0.6553 |
| **Total / Pond.** | **Cuenca Fonce (`24027010`)** | **2 098.85** | **38.41** | **28.63** | **72.14** | **113.74** | **214.75** | **0.5912** |

### 1.1 Calculo explicito capa por capa de $\text{AWC}_i$ (ejemplo unidad `24027030` Nemizaque / Pienta)

Para cada capa $j$ de espesor $\Delta z_j$ (mm), la lamina de agua disponible se calcula a partir de los rasters SoilGrids v2.0 (`wv0033` a $-33\text{ kPa}$ y `wv1500` a $-1\,500\text{ kPa}$, divididos entre `1 000`) y se integra hasta la profundidad radicular efectiva $z_{r,i} = 2\,000\text{ mm}$ (`D9`):

$$\text{AWC}_i = \sum_{j=1}^{6} \left(\theta_{\text{FC},j} - \theta_{\text{WP},j}\right) \cdot \Delta z_j$$

| Capa $j$ | $\Delta z_j$ (mm) | $\theta_{\text{FC},j}$ ($\text{cm}^3/\text{cm}^3$) | $\theta_{\text{WP},j}$ ($\text{cm}^3/\text{cm}^3$) | $\theta_{\text{FC},j} - \theta_{\text{WP},j}$ | $\text{AWC}_j$ (mm) | $\text{AWC}$ acum. (mm) |
|---|---:|---:|---:|---:|---:|---:|
| `0-5 cm` | 50 | 0.33359 | 0.19481 | 0.13879 | 6.939 | 6.94 |
| `5-15 cm` | 100 | 0.33247 | 0.19448 | 0.13799 | 13.799 | 20.74 |
| `15-30 cm` | 150 | 0.33068 | 0.19610 | 0.13459 | 20.188 | 40.93 |
| `30-60 cm` | 300 | 0.32765 | 0.21021 | 0.11745 | 35.234 | **76.16** (`0-60 cm`) |
| `60-100 cm` | 400 | 0.32684 | 0.21426 | 0.11259 | 45.034 | **121.19** (`0-100 cm`) |
| `100-200 cm` | 1 000 | 0.32973 | 0.21765 | 0.11208 | 112.080 | **233.27** (`0-200 cm`, $z_{r,i}$) |

- **Verificacion de suma ($z_{r,i} = 2\,000\text{ mm}$):** $6.939 + 13.799 + 20.188 + 35.234 + 45.034 + 112.080 = \mathbf{233.27\text{ mm}}$. El detalle completo de las 36 capas esta en `resultados/suelos/suelos_capas_unidades_fonce.csv` y el ejemplo paralelo de `24027040` Mogoticos (`213.96 mm`) en `resultados/suelos/ejemplo_calculo_awc_24027040.md`.
- **Figuras y tablas de F3:** `resultados/suelos/suelos_unidades_fonce.csv`, `resultados/suelos/suelos_capas_unidades_fonce.csv`, `resultados/suelos/comparacion_camels_col.csv`, `resultados/suelos/fig_mapa_unidades_awc.png`.

---

## 2. Modulo B: Fisica de suelos con Rosetta H3, Darcy paso a paso y acuifero libre ($S_y$)

Con las 36 capas reales (`6 unidades x 6 profundidades`) de SoilGrids (`codigo/30_modulo_b_rosetta_darcy.py`, `H19`), se estimaron parametros hidraulicos de van Genuchten-Mualem (`rosetta-soil` H3: $\theta_r, \theta_s, \alpha, n, K_s$, `resultados/modulo_b/rosetta_parametros_capas.csv`):

1. **Contraste Rosetta H3 vs. SoilGrids (`resultados/modulo_b/contraste_rosetta_vs_soilgrids.csv`):** Rosetta (entrenado en suelos minerales templados) predice $\theta_{CC}$ mayor que SoilGrids (`ME = +0.0668 cm3/cm3`, `RMSE = 0.0673`) y $\theta_{PMP}$ menor (`ME = -0.0240 cm3/cm3`), duplicando casi el $\text{AWC}$ volumetrico (`ME = +0.0908`). SoilGrids captura mejor el comportamiento real de suelos tropicales andinos con alto carbono organico (`SOC = 39.7 g/kg` medio en capas).
2. **Mecanismos de escorrentia (`resultados/modulo_b/mecanismos_escorrentia_lluvia.csv`):** $K_s$ superficial (`855.5–968.0 mm/dia`) y subsuperficial (`395.6–462.4 mm/dia` en `100-200 cm`) superan ampliamente la lluvia diaria maxima areal de IMERG (`56.7–104.3 mm/dia`) y de pluviometros (`114.8 mm/dia`), con **0 dias** donde $P > K_s$. Por tanto, a escala diaria no domina el exceso de infiltracion (Horton), sino la **escorrentia por saturacion (Dunne)** y el **flujo subsuperficial lateral** favorecido por la caida vertical de $K_s$ con la profundidad ($K_{s,0-5}/K_{s,100-200} = 1.49\text{–}1.63$).
3. **Flujo de Darcy paso a paso en `24027040` Mogoticos (`resultados/modulo_b/darcy_paso_a_paso_24027040.md`):**
   - *Flujo vertical no saturado (`5-15 cm` a `30-60 cm`, $\Delta z = 35\text{ cm}$):* $q_z$ pasa de `0.015 mm/dia` en condicion seca ($\psi_1=-10\,000$, $\psi_2=-15\,000\text{ cm}$) a `2.332 mm/dia` en drenaje gravitacional ($\psi=-330\text{ cm}$) y `155.316 mm/dia` en frente humedo ($\psi_1=-30\text{ cm}$).
   - *Flujo lateral saturado en ladera ($q_{\text{lat}} = K_s \sin\beta$):* entre `36.9–77.6 mm/dia` a $5^\circ$ y `179.1–376.5 mm/dia` a $25^\circ$.
4. **Actividad 3 del Modulo B — Acuifero libre ($S_y$), flujo saturado, sensibilidad y discusion $S_y$ vs. $n_e$:** en la capa `100-200 cm` de `24027040` ($K_s = 0.4239\text{ m/dia}$, $\theta_s = 0.5250$, $\theta_{CC,\text{SG}} = 0.3424 \Rightarrow S_y \approx n_e = 0.1826$), para $A_{\text{trans}} = 500\text{ m}^2$ y $L = 200\text{ m}$:
   - *Tres cargas hidraulicas ($\Delta H = 4, 10, 20\text{ m}$; $i = 0.02, 0.05, 0.10$):* $Q$ pasa de `4.24 m3/d` (`0.049 L/s`) a `10.60 m3/d` (`0.123 L/s`, caso base) y `21.19 m3/d` (`0.245 L/s`); la velocidad real en poros ($v = j/n_e$: `0.04643`, `0.11607` y `0.23215 m/d`) es **$5.48\times$ mayor** que la velocidad aparente de Darcy ($j$: `0.00848`, `0.02119` y `0.04239 m/d`), reduciendo el tiempo de transito real en `200 m` de `11.79` a `4.72` y `2.36` anos (frente a `64.59`, `25.84` y `12.92` anos aparentes con $j$).
   - *Dos descensos freaticos en $1\text{ km}^2$:* $\Delta h_1 = -0.20\text{ m}$ libera **$-36\,518\text{ m}^3$** (`36.52 mm`) y $\Delta h_2 = -0.50\text{ m}$ libera **$-91\,295\text{ m}^3$** (`91.29 mm`).
   - *Sensibilidad ($i = 0.05$, $\Delta h = -0.50\text{ m}$):* variar $K_s$ en $\pm 30\,\%$ (`0.2967–0.5510 m/d`) o usar la capa `30-60 cm` (`0.5796 m/d`) escala linealmente $Q$ (`7.42–14.49 m3/d`) y $v$ (`0.08125–0.15872 m/d`; $t_{\text{real}} = 6.74\text{–}3.45$ anos) sin alterar $\Delta V$; variar $S_y$ entre `0.12` y `0.25` mantiene $Q$ invariante (`10.60 m3/d`), pero cambia $\Delta V$ de `-60 000` a `-125 000 m3` (`60.0–125.0 mm`) y $v$ de `0.17662` a `0.08478 m/d` ($t_{\text{real}} = 3.10\text{–}6.46$ anos).
   - *Discusion $S_y$ vs. $n_e$:* aunque numericamente se aproxima $S_y = \theta_s - \theta_{\text{ret}}$ a $n_e$, $S_y$ cuantifica el volumen drenable por gravedad (almacenamiento) mientras $n_e$ mide la fraccion de poros interconectados activos para el transporte advectivo; en suelos andinos arcillosos (`36–43 %` arcilla) los microporos con agua inmovil y porosidad muerta suelen hacer $n_e < S_y$.
5. **Actividad 6 del Modulo B — Diagnostico de mecanismos de escorrentia y flujo preferencial (`resultados/modulo_b/darcy_paso_a_paso_24027040.md`):**
   - *(a) Horton vs. Dunne:* a escala diaria no domina el exceso de infiltracion (Horton) porque $K_s$ superficial (`855.5–968.0 mm/d`) y subsuperficial (`395.6–462.4 mm/d`) supera la lluvia maxima diaria de IMERG (`104.3 mm/d`) y pluviometros (`114.8 mm/d`, `0` dias con $P > K_s$); predomina la **escorrentia por saturacion variable (Dunne)** y el **flujo subsuperficial lateral** favorecido por $K_{s,0-5}/K_{s,30-60} = 1.49\text{–}1.63$.
   - *(b) Flujo preferencial en suelos arcillosos (`34.8–43.1 %`):* la baja densidad aparente (`0.98–1.13 g/cm3`) y el alto SOC (`22.5–72.9 g/kg`) desarrollan estructura granular estable, grietas de contraccion-expansion en estiaje, bioporos de raices/fauna y macroporos en el contacto suelo-saprolito, sosteniendo $K_s = 395\text{–}968\text{ mm/d}$ y *bypass* vertical rapido sin encharcamiento superficial.
   - *(c) Instrumentacion de campo para comprobarlo:* (i) tensiometros o sondas TDR/FDR en perfil (`10, 30, 60, 100 cm`) para detectar llegada temprana por macroporos; (ii) piezómetros someros en ladera y valle para medir ascenso freatico hasta superficie (Dunne); (iii) pluviografos subhorarios (`5–15 min`) para contrastar $I_{\max}$ contra $K_s$; y (iv) trazadores ambientales ($\delta^{18}\text{O}$, $\delta^2\text{H}$, conductividad electrica) para separar agua nueva y vieja.
   - *(d) Limitacion del paso diario:* la agregacion a 24 h promedia picos convectivos cortos (`15–60 min`) que podrian superar localmente $K_s$, oculta tiempos de transito ladera-cauce subdiarios ($T_c \approx 4\text{–}10\text{ h}$) y hace que $FC$, $\beta$ y $PERC$ absorban por equifinalidad tanto Dunne como flujo preferencial.
- **Figuras y tablas de Modulo B:** `resultados/modulo_b/rosetta_parametros_capas.csv`, `resultados/modulo_b/contraste_rosetta_vs_soilgrids.csv`, `resultados/modulo_b/mecanismos_escorrentia_lluvia.csv`, `resultados/modulo_b/darcy_paso_a_paso_24027040.md`, `resultados/modulo_b/fig_curvas_retencion_theta_psi.png`, `resultados/modulo_b/fig_conductividad_k_theta.png`, `resultados/modulo_b/fig_contraste_rosetta_soilgrids.png` y `resultados/modulo_b/fig_mecanismos_ks_vs_lluvia.png`.

---

## 3. Modelacion semidistribuida M4a, M4b y calibracion de $\lambda^*$ en V1 (Seccion 6.4)

Con `codigo/35_m4b_calibracion_y_act4.py` (`H22`) se calibro en V1 (`1999–2010`) el factor global $\lambda$ en $FC_i = \lambda \cdot \text{AWC}_{200\text{cm},i}$, manteniendo `beta`, `PERC`, `k1`, `k2` de `M2_V1` y `LP_i` a priori de MapBiomas 2022 (`resultados/m4/comparacion_m4b_lambda_vs_m4a_hom.csv`, `resultados/m4/fig_m4b_lambda_calibracion.png`):

- **Parametro optimo:** $\lambda^* = 2.1578$, que lleva el almacenamiento efectivo ponderado a $FC_{\text{pond}} = 463.40\text{ mm}$ (`413.76–503.35 mm` entre unidades), inferior a `FC = 800.0 mm` de `M2_V1` porque `LP_pond = 0.5912` (< `0.7509` de `M2_V1`) incrementa la evapotranspiracion real (`E = 1 085.4` vs `983.5 mm/ano`).

| Modelo | $\lambda$ | $FC_{\text{pond}}$ (mm) | $\text{LP}_{\text{pond}}$ | `A_NSE` | `A_logNSE` | `B_NSE` | `B_logNSE` | `B_KGE` | `B_PBIAS` (%) | $E$ (mm/ano) | $q_b/q$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `M4a_V1` | -- | 800.00 | 0.7509 | 0.6194 | 0.6749 | 0.6492 | 0.6804 | 0.6946 | +1.15 | 983.5 | 0.7252 |
| `M4b_V1_sin_escalar` | 1.0000 | 214.75 | 0.5912 | 0.5880 | 0.5255 | 0.6436 | 0.6109 | 0.7697 | -4.27 | 1 056.4 | 0.7086 |
| `M4b_lambda_V1` | 2.1578 | 463.40 | 0.5912 | 0.5981 | 0.6253 | 0.6453 | 0.6801 | 0.6879 | -6.82 | 1 085.4 | 0.7404 |
| `M4b_lambda_hom_FC` | 2.1578 | 463.40 | 0.5912 | 0.5988 | 0.6264 | 0.6459 | 0.6810 | 0.6880 | -6.80 | 1 085.3 | 0.7404 |
| `M4b_lambda_hom_FCLP` | 2.1578 | 463.40 | 0.5912 | 0.5993 | 0.6270 | 0.6461 | 0.6823 | 0.6880 | -6.87 | 1 086.8 | 0.7413 |

**Hallazgo de Seccion 6.4:** escalar `FC_i` con $\lambda^* = 2.1578$ recupera el ajuste de estiaje en validacion (`B_logNSE` sube de `0.6109` a `0.6801`, practicamente igualando a `M4a_V1` `0.6804`). Sin embargo, al contrastar `M4b_lambda_V1` contra su contraparte homogenea (`FC_hom = 463.40 mm`), las metricas difieren en menos de `0.0022` (siendo incluso levemente superior la version homogenea), lo que confirma que la variabilidad moderada de $\text{AWC}_i$ entre las 6 unidades ($\pm 10\,\%$) no produce ganancia neta frente a la agregacion espacial en San Gil.
- **Figuras y tablas de M4a/M4b ($\lambda^*$):** `resultados/m4/coberturas_mapbiomas_unidades.csv`, `resultados/m4/comparacion_m2_m4a_m4b.csv`, `resultados/m4/parametros_m4b_lambda.csv`, `resultados/m4/barrido_lambda_m4b.csv`, `resultados/m4/comparacion_m4b_lambda_vs_m4a_hom.csv`, `resultados/m4/fig_hidrogramas_m2_m4a_m4b.png`, `resultados/m4/fig_dispersion_m2_m4a_m4b.png`, `resultados/m4/fig_metricas_m2_m4a_m4b.png` y `resultados/m4/fig_m4b_lambda_calibracion.png`.

---

## 4. Actividad 4 (Seccion 6.0A): Comparacion controlada con `paso_m2` y perturbacion OAT

Bajo identica lluvia $P(t)$, $ET_p(t)$ de la cuenca (`1999–2022`), iguales `beta`, `LP`, `k1`, `k2` de `V1` e identica saturacion inicial $SM_0/FC = 0.50$ (`resultados/actividad4/comparacion_act4_suelos_y_oat.csv`), se compararon dos parametrizaciones de suelo y se perturbaron individualmente (uno a la vez, OAT) `FC` y `PERC` (`fig_act4_suelos_hidrogramas_sm.png`, `fig_act4_perturbacion_oat_fc_perc.png`):

| Escenario | Grupo | `FC` (mm) | `PERC` (mm/d) | $Q$ (mm/ano) | $E$ (mm/ano) | $Q/P$ | $q_b/q$ | $q_{\max}$ (mm/d) | $q_{p95}$ (mm/d) | $q_{p05}$ (mm/d) | $CV_q$ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Andisol_profundo_cabecera` | Suelo ref. | 450.0 | 4.5 | 1 341.6 | 987.3 | 0.5753 | 0.8112 | 14.07 | 7.399 | 1.009 | 0.5376 |
| `Arcilloso_somero_intercuenca` | Suelo ref. | 190.0 | 1.5 | 1 358.0 | 973.3 | 0.5823 | 0.3646 | 16.47 | 8.085 | 0.736 | 0.6348 |
| `OAT_FC_150` | OAT `FC` | 150.0 | 3.0 | 1 361.9 | 969.6 | 0.5840 | 0.6169 | 16.93 | 8.167 | 0.769 | 0.6307 |
| `OAT_FC_650` | OAT `FC` | 650.0 | 3.0 | 1 335.9 | 991.2 | 0.5728 | 0.6521 | 13.59 | 7.335 | 1.036 | 0.5394 |
| `OAT_PERC_0.5` | OAT `PERC` | 320.0 | 0.5 | 1 348.3 | 982.1 | 0.5782 | 0.1325 | 15.03 | 7.792 | 0.653 | 0.6062 |
| `OAT_PERC_6.0` | OAT `PERC` | 320.0 | 6.0 | 1 347.9 | 982.1 | 0.5780 | 0.8965 | 14.52 | 7.365 | 0.955 | 0.5414 |

- **Control de `FC`:** controla la particion lluvia-evaporacion/recarga en el tanque $SM$; aumentar `FC` de `150` a `650 mm` incrementa $E$ (`+21.6 mm/ano`), reduce $Q/P$ (`0.5840 -> 0.5728`), amortigua los picos (`q_max: 16.93 -> 13.59 mm/d`) y sostiene el estiaje (`q_p05: 0.769 -> 1.036 mm/d`).
- **Control de `PERC`:** actua exclusivamente aguas abajo de $SM$ (dejando invariantes `SM_medio = 201.9 mm` y `E = 982.1 mm/ano`), pero redistribuye radicalmente el flujo entre respuesta rapida y lenta (`qb/q: 0.1325 -> 0.8965` al pasar `PERC` de `0.5` a `6.0 mm/d`).
- **Figuras y tablas de Actividad 4:** `resultados/actividad4/comparacion_act4_suelos_y_oat.csv`, `resultados/actividad4/series_act4_suelos_controlados.csv`, `resultados/actividad4/fig_act4_suelos_hidrogramas_sm.png`, `resultados/actividad4/fig_act4_perturbacion_oat_fc_perc.png`, y contraste espacial por unidad en `resultados/f8/actividad4_unidades_m4a_m4b.csv` y `resultados/f8/fig_actividad4_unidades.png`.

---

## 5. F8: Balances cerrados por episodio y firmas hidrologicas en validacion (`2011–2022`)

Con `codigo/36_f8_balances_validacion_firmas.py` (`H23`) se verifico el cierre exacto de masa en los 3 episodios contrastantes de 90 dias (`D-F8E`, `resultados/f8/balances_episodios_f8.csv`) y se compararon las firmas en validacion (`2011–2022`, `n = 4 067` dias con caudal observado, `resultados/f8/firmas_validacion_2011_2022_f8.csv`). Los tres episodios seleccionados representan: (1) **episodio de creciente / periodo humedo** (`2022-10-01` a `2022-12-29`, fase maxima de La Nina 2022, $P = 701.8\text{ mm}$); (2) **episodio de recesion prolongada / estiaje** (`2015-12-14` a `2016-03-12`, sequia asociada a El Nino 2015–2016, $P = 219.2\text{ mm}$); y (3) **episodio de transicion seca-humeda / humeda-seca** (`2017-10-24` a `2018-01-21`, paso de la segunda temporada de lluvias de octubre-noviembre hacia la recesion de enero, $P = 578.7\text{ mm}$).

### 5.1 Balances cerrados por episodio (`|residuo_mm| <= 2.77e-13 mm`)

| Episodio | Modelo | $P$ (mm) | $E$ (mm) | $Q$ (mm) | $\Delta SM$ (mm) | $\Delta SUZ$ (mm) | $\Delta SLZ$ (mm) | $\Delta T$ (mm) | $\Delta S_{\text{tot}}$ (mm) | Residuo (mm) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Humedo (`2022-10-01`–`12-29`) | `M2_NASH` | 701.8 | 268.1 | 495.6 | -21.1 | -9.9 | -28.6 | -2.4 | -62.0 | `2.77e-13` |
| Humedo (`2022-10-01`–`12-29`) | `M4a_NASH` | 701.8 | 267.8 | 495.5 | -21.6 | -10.5 | -26.9 | -2.5 | -61.5 | `-8.53e-14` |
| Humedo (`2022-10-01`–`12-29`) | `M4b_lambda_V1` | 701.8 | 267.7 | 498.0 | -25.3 | -16.2 | -22.4 | 0.0 | -63.9 | `-1.92e-13` |
| Seco (`2015-12-14`–`2016-03-12`) | `M2_NASH` | 219.2 | 171.4 | 97.7 | -47.8 | 0.0 | -2.2 | 0.0 | -50.0 | `-5.68e-14` |
| Seco (`2015-12-14`–`2016-03-12`) | `M4a_NASH` | 219.2 | 171.4 | 98.2 | -48.2 | 0.0 | -2.2 | 0.0 | -50.4 | `-8.53e-14` |
| Seco (`2015-12-14`–`2016-03-12`) | `M4b_lambda_V1` | 219.2 | 220.0 | 79.8 | -74.7 | 0.0 | -5.8 | 0.0 | -80.5 | `1.14e-13` |
| Transicion (`2017-10-24`–`2018-01-21`) | `M2_NASH` | 578.7 | 259.3 | 335.7 | -9.5 | -0.2 | -6.5 | -0.1 | -16.3 | `3.55e-14` |
| Transicion (`2017-10-24`–`2018-01-21`) | `M4a_NASH` | 578.7 | 258.3 | 336.3 | -9.2 | -0.8 | -5.5 | -0.3 | -15.9 | `-1.07e-14` |
| Transicion (`2017-10-24`–`2018-01-21`) | `M4b_lambda_V1` | 578.7 | 269.5 | 319.5 | -3.4 | -2.6 | -4.3 | 0.0 | -10.3 | `8.53e-14` |

### 5.2 Firmas hidrologicas en validacion (`2011–2022`, `n = 4 067` dias)

| Serie | $\bar{Q}$ (mm/d) | $Q_{P05}$ (mm/d) | $Q_{P50}$ (mm/d) | $Q_{P95}$ (mm/d) | $Q_{\max}$ (mm/d) | $Q/P$ | $\text{BFI}_{\text{LH}}$ | $S_{\text{FDC,ln}}$ | $r_1$ (lag-1) | $k_{\text{rec}}$ ($\text{d}^{-1}$) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Observado** | **3.4957** | **1.1993** | **2.6980** | **8.4282** | **20.583** | **0.5646** | **0.5925** | **1.6195** | **0.8001** | **0.0377** |
| `M2_NASH` | 3.4873 | 1.0267 | 3.0026 | 7.3574 | 13.750 | 0.5632 | 0.6411 | 1.3526 | 0.9613 | 0.0857 |
| `M4a_NASH` | 3.5016 | 1.0201 | 3.0328 | 7.3510 | 13.766 | 0.5655 | 0.6319 | 1.4032 | 0.9611 | 0.0857 |
| `M4b_lambda_V1` | 3.2573 | 0.9016 | 2.7764 | 7.0250 | 13.483 | 0.5261 | 0.6429 | 1.4407 | 0.9644 | 0.0854 |

En validacion (`2011–2022`), `M2_NASH` y `M4a_NASH` reproducen el caudal medio y el coeficiente de escorrentia $Q/P$ con error $< 0.3\,\%$, mientras `M4b_lambda_V1` subestima `Q/P` en `-6.8 %` por la mayor $E$ de `LP_i`. Los tres modelos sobreestiman el `BFI` (`0.632–0.643` vs `0.593`) y la autocorrelacion diaria `r1` (`0.961–0.964` vs `0.800`), a la vez que subestiman `Q_max`, `Q_P95` y la pendiente central `S_FDC_ln`, y duplican la tasa de recesion seca mediana (`k_rec = 0.0854–0.0857 /d` vs `0.0377 /d` observado), lo que evidencia que el acuifero real descarga mas lento en estiaje que el tanque lento calibrado (`k2 ~ 0.082 /d`).

- **Figuras, series y tablas de F8:** `resultados/f8/balances_episodios_f8.csv` (3 episodios cerrados), `resultados/f8/episodios_almacenamientos_f8.csv`, `resultados/f8/series_validacion_2011_2022_f8.csv` (serie diaria `2011–2022` de `SM/FC`, `SUZ`, `SLZ`, `q0`, `q1`, `q2`), `resultados/f8/firmas_validacion_2011_2022_f8.csv`, `resultados/f8/fig_episodios_almacenamientos_f8.png`, `resultados/f8/fig_validacion_2011_2022_f8.png` y `resultados/f8/fig_firmas_validacion_2011_2022_f8.png`.

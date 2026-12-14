# Flujo de Darcy paso a paso: Puente Cabra (Mogoticos) (24027040)

## 1. Flujo vertical no saturado entre 5-15 cm ($z_1 = 10$ cm) y 30-60 cm ($z_2 = 45$ cm)
- Separacion vertical: $\Delta z = z_2 - z_1 = 35.0$ cm.
- Capa 1 (`5-15cm`): $\theta_r=0.1171$, $\theta_s=0.5431$, $\alpha=0.00707\text{ cm}^{-1}$, $n=1.3652$, $K_s=75.87$ cm/dia.
- Capa 2 (`30-60cm`): $\theta_r=0.1224$, $\theta_s=0.5401$, $\alpha=0.00787\text{ cm}^{-1}$, $n=1.3409$, $K_s=57.96$ cm/dia.
- Carga hidraulica total (eje $z$ positivo hacia abajo): $H_k = \psi_k - z_k$.
- Conductividad efectiva de interfaz (media geometrica): $K_{\text{eff}} = \sqrt{K_1(\theta_1) \cdot K_2(\theta_2)}$.
- Ecuacion de Darcy-Buckingham: $q_z = -K_{\text{eff}} \frac{H_2 - H_1}{z_2 - z_1}$ (positivo = flujo descendente).

| Escenario | $\psi_1$ (cm) | $\psi_2$ (cm) | $\theta_1$ | $\theta_2$ | $K_1$ (cm/d) | $K_2$ (cm/d) | $K_{\text{eff}}$ (cm/d) | $-\Delta H/\Delta z$ | $q_z$ (cm/d) | $q_z$ (mm/d) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Seco (cercano a PMP) | -10000 | -15000 | 0.2069 | 0.2045 | 2.212e-05 | 4.596e-06 | 1.008e-05 | 143.857 | 0.0015 | 0.015 |
| Capacidad de campo (drenaje gravitacional) | -330 | -330 | 0.4076 | 0.4059 | 3.114e-01 | 1.746e-01 | 2.332e-01 | 1.000 | 0.2332 | 2.332 |
| Frente de infiltracion humedo | -30 | -330 | 0.5303 | 0.4059 | 1.508e+01 | 1.746e-01 | 1.623e+00 | 9.571 | 15.5316 | 155.316 |

## 2. Flujo subsuperficial lateral saturado en ladera ($q_{\text{lat}} = K_s \sin\beta$)
Pendientes parametricas representativas de laderas andinas (5, 15 y 25 grados):

| Capa (cm) | Espesor (mm) | $K_s$ (cm/d) | $q_{\text{lat}}$ ($5^\circ$, mm/d) | $q_{\text{lat}}$ ($15^\circ$, mm/d) | $q_{\text{lat}}$ ($25^\circ$, mm/d) |
|---|---:|---:|---:|---:|---:|
| 0-5cm | 50 | 89.08 | 77.6 | 230.5 | 376.5 |
| 5-15cm | 100 | 75.87 | 66.1 | 196.4 | 320.6 |
| 15-30cm | 150 | 65.40 | 57.0 | 169.3 | 276.4 |
| 30-60cm | 300 | 57.96 | 50.5 | 150.0 | 245.0 |
| 60-100cm | 400 | 44.64 | 38.9 | 115.5 | 188.7 |
| 100-200cm | 1000 | 42.39 | 36.9 | 109.7 | 179.1 |

## 3. Actividad 3 (Modulo B): flujo saturado, almacenamiento libre ($S_y$) y velocidad en poros ($j/n_e$)
Tomando la capa profunda `100-200cm` de 24027040: $K_s = 42.39$ cm/dia $= 0.4239$ m/dia; $\theta_s = 0.5250$ y $\theta_{CC,\text{SG}} = 0.3424$ $\Rightarrow S_y \approx n_e = \theta_s - \theta_{CC} = 0.1826$. Seccion transversal $A_{\text{trans}} = 100\text{ m} \times 5\text{ m} = 500\text{ m}^2$ y longitud $L = 200$ m.

### 3.1 Flujo saturado ($Q = K_s A_{\text{trans}} i$) y velocidad en poros ($v = j/n_e$) para tres cargas hidraulicas

| $\Delta H$ (m) | Gradiente $i$ (-) | $Q$ ($\text{m}^3$/d) | $Q$ (L/s) | $j$ Darcy (m/d) | $v = j/n_e$ (m/d) | $t_{\text{real}}$ (anos) | $t_{\text{aparente}}$ (anos) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.020 | 4.24 | 0.049 | 0.00848 | 0.04643 | 11.79 | 64.59 |
| 10 (caso base) | 0.050 | 10.60 | 0.123 | 0.02119 | 0.11607 | 4.72 | 25.84 |
| 20 | 0.100 | 21.19 | 0.245 | 0.04239 | 0.23215 | 2.36 | 12.92 |

### 3.2 Cambio de almacenamiento en acuifero libre ($\Delta V = S_y A \Delta h$) en $A = 1\text{ km}^2$

| Descenso $\Delta h$ (m) | Volumen drenado $\Delta V$ ($\text{m}^3$) | Lamina equivalente (mm) |
|---:|---:|---:|
| -0.20 | -36,518 | 36.52 |
| -0.50 | -91,295 | 91.29 |

### 3.3 Analisis de sensibilidad ($i = 0.05$, $\Delta h = -0.50$ m)
**a) Sensibilidad a $K_s$ ($\pm 30\,\%$ y contraste con capa subsuperficial `30-60cm`, $S_y = 0.1826$ fijo):**

| Escenario | $K_s$ (m/d) | $Q$ ($\text{m}^3$/d) | $\Delta V$ ($\text{m}^3$) | $v$ (m/d) | $t_{\text{real}}$ (anos) |
|---|---:|---:|---:|---:|---:|
| Ks -30 % | 0.2967 | 7.42 | -91,295 | 0.08125 | 6.74 |
| Ks base (100-200 cm) | 0.4239 | 10.60 | -91,295 | 0.11607 | 4.72 |
| Ks +30 % | 0.5510 | 13.78 | -91,295 | 0.15090 | 3.63 |
| Capa 30-60 cm (contraste) | 0.5796 | 14.49 | -91,295 | 0.15872 | 3.45 |

**b) Sensibilidad a $S_y$ ($0.12$ a $0.25$, $K_s = 0.4239$ m/d fijo):**

| Escenario | $S_y$ (-) | $Q$ ($\text{m}^3$/d) | $\Delta V$ ($\text{m}^3$) | Lamina (mm) | $v$ (m/d) | $t_{\text{real}}$ (anos) |
|---|---:|---:|---:|---:|---:|---:|
| Sy bajo (arcilloso) | 0.1200 | 10.60 | -60,000 | 60.0 | 0.17662 | 3.10 |
| Sy base (100-200 cm) | 0.1826 | 10.60 | -91,295 | 91.3 | 0.11607 | 4.72 |
| Sy alto (franco-arenoso) | 0.2500 | 10.60 | -125,000 | 125.0 | 0.08478 | 6.46 |

### 3.4 Discusion conceptual: rendimiento especifico ($S_y$) vs. porosidad efectiva ($n_e$)
Aunque en primera aproximacion hidrogeologica se iguala el rendimiento especifico ($S_y = \theta_s - \theta_{\text{ret}}$) con la porosidad efectiva ($n_e$), ambos conceptos describen procesos fisicos distintos. $S_y$ mide la fraccion de volumen total de suelo o acuifero que drena por gravedad al descender el nivel freatico (controlando el almacenamiento $\Delta V = S_y A \Delta h$), mientras que $n_e$ representa la fraccion de poros interconectados que participan activamente en el transporte advectivo ($v = j / n_e$). En suelos andinos arcillosos y ricos en materia organica como los del Fonce (`36-43 %` de arcilla), parte del espacio poroso contiene agua retenida en microporos, peliculas capilares o poros sin salida (porosidad muerta) que no contribuye al flujo preferencial; por ello, en condiciones reales de campo suele cumplirse que $n_e < S_y$, lo que implica velocidades reales de trazadores aun mayores (y tiempos de transito menores) que los estimados usando $n_e = S_y$.

## 4. Actividad 6 (Modulo B): diagnostico de mecanismos de escorrentia y flujo preferencial
### (a) Horton vs. Dunne en la cuenca del rio Fonce
A escala diaria no domina el exceso de infiltracion (Horton), pues la conductividad hidraulica saturada superficial ($K_s = 855.5\text{--}968.0$ mm/dia en `0-5 cm`) y subsuperficial ($395.6\text{--}462.4$ mm/dia en `100-200 cm`) supera ampliamente la lluvia diaria maxima areal de IMERG ($56.7\text{--}104.3$ mm/dia) y de pluviometros depurados ($114.8$ mm/dia), con **0 dias** en 1998-2022 donde $P > K_s$. En consecuencia, predominan la **escorrentia por saturacion variable (Dunne)** en zonas bajas/concavas y el **flujo subsuperficial lateral (hipodermico)**, favorecido por la caida vertical de $K_s$ con la profundidad (impedancia hidraulica $K_{s,0\text{--}5}/K_{s,30\text{--}60} = 1.49\text{--}1.63$).

### (b) Flujo preferencial en suelos arcillosos (`34.8-43.1 %` de arcilla)
Aunque la fraccion textural de arcilla es elevada (`34.8-43.1 %` por unidad), los horizontes superficiales del Fonce presentan baja densidad aparente ($\rho_b = 0.98\text{--}1.13\text{ g/cm}^3$) y alto carbono organico ($\text{SOC} = 22.5\text{--}72.9$ g/kg en Andisoles e Inceptisoles). Esta combinacion desarrolla estructura granular estable (agregacion por alofano y materia organica), grietas de contraccion-expansion durante estiajes, bioporos de raices y fauna edafica, y macroporos en el contacto suelo-saprolito. Dichas vias explican los valores altos de $K_s$ efectiva ($395\text{--}968$ mm/dia) y permiten un *bypass* vertical rapido hacia la zona subsuperficial sin encharcamiento generalizado en superficie.

### (c) Observaciones de campo e instrumentacion para comprobar el mecanismo dominante
1. **Tensiometros o sondas de humedad TDR/FDR en perfil (`10, 30, 60, 100 cm`):** para detectar llegadas tempranas de agua a horizontes profundos por macroporos antes de saturar las capas intermedias.
2. **Piezometros someros en laderas y fondos de valle:** para registrar el ascenso del nivel freatico hasta la superficie durante tormentas y verificar la expansion de areas saturadas (Dunne).
3. **Pluviografos subhorarios (`5-15 min`):** para comparar la intensidad instantanea $I_{\max}$ de tormentas convectivas contra $K_s$ superficial y descartar o acotar pulsos hortonianos breves.
4. **Trazadores ambientales ($\delta^{18}\text{O}$, $\delta^2\text{H}$ y conductividad electrica):** para separar el agua nueva de lluvia del agua vieja desplazada desde la matriz del suelo y el acuifero.

### (d) Por que un modelo conceptual a paso diario no identifica mecanismos subdiarios
La agregacion temporal a 24 h promedia los picos de intensidad convectiva (tormentas cortas de `15-60 min` que localmente si podrian superar $K_s$ y generar escorrentia hortoniana transitoria) y oculta tiempos de transito ladera-cauce menores a un dia ($T_c \approx 4\text{--}10$ h en el Fonce). Ademas, a escala diaria los parametros conceptuales agregados como $FC$, $\beta$ y $PERC$ absorben por equifinalidad tanto la saturacion de areas variables (Dunne) como el flujo preferencial rapido, impidiendo distinguirlos unicamente a partir del hidrograma diario en San Gil.

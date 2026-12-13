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
Tomando la capa profunda `100-200cm` de 24027040: $K_s = 42.39$ cm/dia $= 0.4239$ m/dia; $\theta_s = 0.5250$ y $\theta_{CC,\text{SG}} = 0.3424$ $\Rightarrow S_y \approx n_e = \theta_s - \theta_{CC} = 0.1826$.

1. **Flujo saturado entre dos cargas hidraulicas ($Q = K_s A_{\text{trans}} \Delta H / L$):**
   - Seccion transversal $A_{\text{trans}} = 100\text{ m} \times 5\text{ m} = 500\text{ m}^2$, distancia $L = 200$ m, diferencia de carga $\Delta H = 10.0$ m ($i = \Delta H/L = 0.050$).
   - $Q = 0.4239 \times 500 \times 0.050 = \mathbf{10.60\text{ m}^3/\text{dia}}$ ($0.123$ L/s).
2. **Cambio de almacenamiento en acuifero libre ($\Delta V \approx S_y A \Delta h$):**
   - Para $1\text{ km}^2$ ($A = 10^6\text{ m}^2$) y un descenso freatico $\Delta h = -0.50$ m:
   - $\Delta V = 0.1826 \times 10^6 \times (-0.50) = \mathbf{-91,295\text{ m}^3}$ (lamina equivalente drenada $= 91.3$ mm).
3. **Velocidad de Darcy ($j$) vs velocidad media real en los poros ($v = j/n_e$):**
   - Flujo especifico (Darcy): $j = K_s (\Delta H / L) = 0.4239 \times 0.050 = \mathbf{0.02119\text{ m/dia}}$ (trata toda la seccion como si fuera agua).
   - Velocidad media en los poros: $v = j / n_e = 0.02119 / 0.1826 = \mathbf{0.11607\text{ m/dia}}$ ($5.48\times$ mayor que $j$; tiempo de transito real en $L=200$ m: $4.7$ anos vs $25.8$ anos aparente con $j$).

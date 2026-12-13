# H19: Curvas de retencion, conductividad hidraulica (Rosetta H3) y mecanismos de escorrentia en el Fonce (F7, Modulo B)
Fecha y autor: 2026-12-07, Andrea Gomez Mahecha

Que espero y en que direccion:
1. Al aplicar Rosetta H3 (arena, limo, arcilla y densidad aparente) sobre los horizontes de SoilGrids v2.0, espero que Rosetta subestime la capacidad de retencion hidrica ($\theta_{CC}$ a 330 cm y $\theta_{PMP}$ a 15 000 cm) respecto a los valores reportados por SoilGrids (`wv0033` y `wv1500`), especialmente en los horizontes superficiales (0-30 cm) y en las subcuencas con mayor fraccion de Andisoles (`24027030` Pienta y `24027050` Taquiza).
2. En el perfil vertical espero una caida marcada de la conductividad hidraulica saturada $K_s$ con la profundidad (mayor $K_s$ en 0-15 cm que en 30-100 cm) y que la capacidad de infiltracion superficial ($K_s$ en mm/dia) supere ampliamente la mayoria de las lluvias diarias de la cuenca, haciendo predominar el flujo subsuperficial y la saturacion variable (Dunne) sobre el exceso de infiltracion (Horton) a escala diaria.

Por que (mecanismo fisico):
1. Rosetta H3 se entreno principalmente con suelos minerales templados usando textura y densidad aparente, sin incorporar explicitamente el carbono organico del suelo (SOC). En el Fonce, los horizontes superficiales tienen SOC muy alto (66-77 g/kg) y hasta 45 % de Andisoles (alofano y materia organica con alta microporosidad), lo cual incrementa la retencion de agua a 330 y 15 000 cm en los mapas de SoilGrids respecto a lo que predice solo la textura mineral.
2. En nuestras tablas de SoilGrids la arcilla aumenta con la profundidad (de ~32.7 % en 0-5 cm a ~39.4 % en 100-200 cm) y la densidad aparente sube de 0.98 a 1.13 g/cm3. Ese cambio textural reduce la macroporosidad y genera una impedancia hidraulica subsuperficial entre 30 y 100 cm que frena la percolacion profunda y desvia el agua infiltrada lateralmente por ladera (flujo hipodermico / Darcy saturado), favoreciendo respuestas por saturacion en zonas bajas.

Que resultado me haria cambiar de idea:
1. Que Rosetta H3 sobreestime sistematicamente $\theta_{CC}$ y $\theta_{PMP}$ frente a SoilGrids en los horizontes organicos superficiales (sesgo positivo > +0.03 cm3/cm3 en 0-15 cm) o que no haya diferencia apreciable entre Pienta (45 % Andisoles) y Mogoticos (6 % Andisoles).
2. Que $K_s$ superficial resulte inferior a los percentiles altos de lluvia diaria de la cuenca (p. ej. < 40-50 mm/dia) o que $K_s$ no disminuya entre 0-15 cm y 30-100 cm, lo cual indicaria predominio de escorrentia hortoniana superficial en lugar de flujo subsuperficial.

## Contraste con los resultados (2026-12-07)
1. **Parte 1 (parcialmente refutada en CC, confirmada en PMP):**
   - En $\theta_{PMP}$ (15 000 cm), Rosetta H3 si subestimo ligeramente frente a SoilGrids (`ME = -0.0240`, `RMSE = 0.0249 cm3/cm3` en las 36 capas), como se esperaba.
   - En $\theta_{CC}$ (330 cm), en cambio, la hipotesis se **refuto**: Rosetta H3 sobreestimo sistematicamente (`ME = +0.0668`, `RMSE = 0.0673 cm3/cm3`, superando el criterio de falsacion de `+0.03 cm3/cm3` en 0-15 cm: `+0.0718` en 0-5 cm). La baja densidad aparente ($\rho_b = 0.98\text{--}1.13$ g/cm3) produce una porosidad total alta ($\theta_s \approx 0.52\text{--}0.54$) que, junto con $\alpha$ bajo ($0.0065\text{--}0.0076\text{ cm}^{-1}$ por 33-43 % de arcilla), retiene mas agua a 330 cm en Rosetta H3 que en la PTF de SoilGrids (`~0.33 cm3/cm3`), casi duplicando la AWC (`ME = +0.0908 cm3/cm3`).
2. **Parte 2 (confirmada):**
   - $K_s$ disminuye de 855.5-968.0 mm/dia (0-5 cm) a 525.0-626.0 mm/dia (30-60 cm; razon $1.49\text{--}1.63\times$) y 395.6-462.4 mm/dia (100-200 cm).
   - Ningun dia de 1998-2022 en IMERG (max 104.3 mm/dia) ni en pluviometros depurados (max 135.0 mm/dia; P99 30.8-51.1 mm/dia) supera $K_s$ superficial, descartando escorrentia hortoniana generalizada a escala diaria y respaldando flujo subsuperficial y saturacion variable (Dunne).

Nota al unir (13 dic, Claude): con la depuracion final de pluviometros (D-PL5, Encino fuera) el maximo diario es 114.8 mm/dia (`resultados/modulo_b/mecanismos_escorrentia_lluvia.csv`); el 135.0 de arriba era de la version del 7 dic. La conclusion no cambia (Ks superficial 855-968 mm/dia).

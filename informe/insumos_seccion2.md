# Insumos de la simulacion (seccion 2 del enunciado)

Periodo comun para comparar modelos: 1998-01-01 a 2022-12-31, paso diario, dia local UTC-5 (D5); 1998 es
calentamiento y no entra a las metricas (D-M1e). Todo en mm/dia. Area de la cuenca: 2 098.85 km2, calculada sobre el
poligono (D-M1c). Caudal en lamina: q [mm/dia] = 86.4 Q [m3/s] / A [km2].

| Variable | Fuente | Resolucion original | Unidad original -> modelo | Agregacion a la cuenca | Vacios y su tratamiento |
|---|---|---|---|---|---|
| Caudal Q, San Gil (24027010) | CAMELS-COL (`datos/camels_col/Hydromet_data_24027010.txt`), copiado de la T1 | Diaria, estacion | m3/s -> mm/dia con 86.4 Q/A | Puntual en el cierre | 530 de 9 131 dias sin Q (5.8 %), en 250 rachas; mediana 1 dia, maximo 54 dias (2022-08-08) y 49 (2022-06-03). 22 dias en 1998, 192 en A (1999-2010), 316 en B (2011-2022). No se rellenan ni se ponen en cero: quedan NaN y se excluyen de las metricas y del balance |
| Lluvia satelital P_IMERG | IMERG Final V07 (NASA), Google Earth Engine, `codigo/02_imerg_dia_local_gee.js` | 0.1 grados, 30 min | mm/h -> suma de 48 campos por dia local (05:00-05:00 UTC) | Media ponderada por fraccion de pixel dentro del poligono (ee.Reducer.mean, escala nativa) | Sin vacios. Suma mensual vs IMERG mensual de la T1: razon 0.98-1.00, r 0.99-1.00 |
| Lluvia de pluviometros P_PL | IDEAM, DHIME (descarga del 4 dic 2026), 8 estaciones; 6 usadas | Diaria, dia pluviometrico (cierra 07:00 local) | mm/dia | Thiessen recalculado cada dia con las estaciones que tienen dato (D-M1a); area geodesica | Dias omitidos por DHIME = 0 solo bajo D-PL1; rachas repetidas reemplazadas (D-PL2); Pueblo Viejo y Encino fuera (D-PL3, D-M1b). Cobertura final 84-100 % por estacion; con el Thiessen diario la serie de cuenca no tiene vacios |
| Lluvia de cuenca P | P = (P_IMERG + P_PL)/2 (D3) | Diaria | mm/dia | -- | La diferencia entre productos (PL - IMERG ~ 12 %) se reporta como rango de escenarios de lluvia |
| Lluvia de contraste P_CHIRPS | CAMELS-COL | Diaria | mm/dia | Promedio de cuenca de CAMELS-COL | Solo contraste; no entra a los modelos |
| ETp | ETo Penman-Monteith (FAO-56) de la T2, ERA5-Land en 6 puntos (`datos/tarea2/eto_diaria_puntos.csv`) | Diaria, puntual | mm/dia | Promedio ponderado por area de Voronoi dentro de la cuenca (`datos/tarea2/regiones_voronoi_puntos.geojson`) | Sin vacios en 1998-2022 |
| Coberturas | MapBiomas Colombia 2022 (`datos/mapbiomas/`), recorte de la T1 | 30 m | Clases | Fraccion de area por clase | -- (solo interpretacion) |
| DEM y delimitacion | ALOS 12 m y poligono CAMELS-COL de la T1 (`datos/tarea1/shp/`) | 12 m | m | -- | El DEM no se copia (31 MB); el nucleo no lo usa |
| Textura, densidad aparente, carbono, CC (33 kPa), PMP (1500 kPa) y AWC | SoilGrids v2.0 (ISRIC, WCS), `codigo/31_descargar_soilgrids.py` y `32_suelos_awc_unidades.py`; `datos/soilgrids/` (Andrea Gomez Mahecha) | 250 m, 6 capas hasta 200 cm | 10^-3 cm3/cm3 -> cm3/cm3; AWC en mm = sum_capas (CC - PMP) espesor | Media de pixeles dentro de cada una de las 6 unidades y ponderada por area a la cuenca: AWC 0-200 cm 192-233 mm por unidad, 215 mm en la cuenca (`resultados/suelos/suelos_unidades_fonce.csv`) | Cobertura valida >= 99.8 % de la unidad; la profundidad no viene de SoilGrids: se toma 200 cm por cobertura (D9) |
| Conductividad saturada Ks y curvas de retencion | Rosetta H3 (pedotransferencia) sobre las capas de SoilGrids, `codigo/33_modulo_b_rosetta_darcy.py` (modulo B) | Por capa y unidad | cm/dia -> mm/dia | Por unidad | Solo modulo B; no entra a M1, M2 ni M4 |

Regulacion: el caudal se trata como natural (D-Q1, `informe/regulacion_caudal_fonce.md`). Nieve: no aplica (la
cuenca va de 1 580 a 3 300 m).

Balance anual medio (D-S2a, `codigo/14_balance_anual.py`, `resultados/balance/`): 14 anos con a lo sumo 5 % de dias
sin Q; P 2 310 mm/ano (IMERG 2 157, PL 2 462), q 1 332, C 0.58 (0.54-0.62 segun escenario de lluvia), P - q 978,
ETp 1 170, Budyko-Fu con omega de la T2 1 034, ET real de productos de la T2 1 132 mm/ano.

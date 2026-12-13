# T3_202602_G01_Gomez_Gomez: modelacion hidrologica del rio Fonce en San Gil

Tarea 3 de Hidrologia (2026-02), grupo G01. Simulacion continua diaria lluvia-caudal con modelos conceptuales de
tanques para la cuenca del rio Fonce hasta San Gil (CAMELS-COL 24027010, 2 098.85 km2, Santander).

## Integrantes
- Juan Pablo Gomez
- Andrea Gomez Mahecha

## Alcance
- Nucleo: M1 (embalse lineal), M2 (HBV simplificado), M4a y M4b (HBV semidistribuido), cascada de Nash,
  actividades 1 y 4 de 6.0A.
- Modulo: B (suelos y flujo subsuperficial), actividades 2, 3 y 6 de 6.0A (decision D1, Juan, 11 dic).

## Estructura
| Carpeta | Contenido |
|---|---|
| `codigo/` | Scripts numerados en el orden en que se corren |
| `datos/` | Insumos recortados a la cuenca; cada archivo con su `.meta.json` (origen, fecha, SHA-256) |
| `parametros/` | Rangos de parametros, fijados con commit antes de calibrar |
| `hipotesis/` | Predicciones escritas con commit antes de cada experimento |
| `auditoria/` | Auditoria del codigo del agente (3B.3) y verificaciones a mano |
| `ia/` | Bitacora de uso de IA (3B.4) |
| `resultados/` | Series, metricas y tablas que produce el codigo |
| `figuras/` | Figuras del informe |
| `informe/` | Informe y presentacion en PDF, fuente LaTeX y registro de decisiones (`decisiones.md`) |

`temp/` (si existe) es de trabajo del equipo: no se versiona ni va en el ZIP.

## Orden de ejecucion
```
pip install -r requirements.txt
python codigo/00_copiar_insumos.py --origen RUTA/hidrologia-cuenca-fonce   # solo documenta; datos/ ya trae las copias
python codigo/01_pluviometros_diarios.py                                     # depura la lluvia diaria de DHIME
# codigo/02_imerg_dia_local_gee.js se corre en code.earthengine.google.com (exporta datos/imerg/*.csv a Drive)
python codigo/03_imerg_diaria.py                                             # valida la IMERG diaria
python codigo/04_forzantes_cuenca.py                                         # P, ETp y q de la cuenca (mm/dia)
python codigo/05_traza_m1_excel.py                                          # traza a mano de M1 (auditoria/)
python codigo/06_traza_m2_excel.py                                          # traza a mano de M2, dos dias (auditoria/)
python codigo/07_corrida_m1_prueba.py                                        # M1 con forzantes reales, parametros de prueba
python codigo/08_corrida_m2_prueba.py                                        # M2 con forzantes reales, parametros de prueba
python codigo/09_nash_prueba.py                                              # cascada de Nash sobre qr de M2 (n, k de prueba)
python codigo/10_calibrar_m1.py --sintetico                                # prueba: la calibracion recupera parametros conocidos
python codigo/10_calibrar_m1.py                                            # calibracion V1 de M1 (exige hipotesis/H01_M1_V1.md con commit)
python codigo/13_calibrar_m2.py V1 --sintetico                             # prueba: M2 ajusta un caudal fabricado
python codigo/13_calibrar_m2.py V1   # y V2, V3, V4, KGE                     # calibraciones de M2 (exigen hipotesis/H10-H14 con commit)
python codigo/16_esquema_m2.py                                              # esquema de compartimentos de M2 (figuras/)
python codigo/17_diagnostico_m2_v1.py                                        # diagnostico de M2 V1: errores que se compensan, equifinalidad
python codigo/18_calibrar_m2_nash.py                                         # M2 con cascada de Nash (exige hipotesis/H15 con commit); --sintetico = prueba
python codigo/19_sensibilidad_m2.py                                         # sensibilidad de M2 (6.2, H16) y M1 a P y ETp, sin recalibrar; evento con SM inicial 10/50/90 % de FC
python codigo/20_equifinalidad_m2.py                                        # equifinalidad de M2 (6.3, H17): 2000 juegos por hipercubo latino, aceptables, correlaciones, envolventes en B
python codigo/20_equifinalidad_m2.py 200000                                  # prueba de robustez (D-M2c): salidas con sufijo _200k, ~30 min en 4 nucleos
pytest codigo/pruebas                                                        # pruebas fisicas de los modelos
python codigo/14_balance_anual.py                                          # balance anual medio, seccion 2 (D-S2a)
python codigo/15_traza_m1_controles_excel.py                               # hoja de 3A.3: efecto de cada control de M1 (formulas)
python codigo/21_esquemas_m1_m2nash.py                                     # esquemas de compartimentos de M1 y de M2 con Nash (figuras/)
python codigo/22_tabla_pruebas_fisicas.py                                 # tabla de 3A.4: entradas, esperado y obtenido de cada prueba fisica
python codigo/23_et_modelos_vs_balance.py                                 # seccion 2: ET real de cada modelo contra P - q, Budyko-Fu y la T2
python codigo/24_auditoria_3B3.py                                        # auditoria 3B.3: una prueba por riesgo, salida en resultados/auditoria/
python codigo/25_semillas_v1.py m1 20261211                                # (y m1 20261212, m2 20261211, m2 20261212) robustez a la semilla de V1
python codigo/26_firmas_hidrologicas.py                                   # seccion 6.1: firmas hidrologicas, observado contra M1 V1, M2 V1 y M2 Nash (H18)
python codigo/27_balance_eventos_m1.py                                 # seccion 6.0: balance de masa de M1 por bloque (calentamiento, A, B) y por evento (10 dias pico de P)
python codigo/28_figuras_informe.py                                       # figuras del informe desde resultados/ (no corre modelos)
python codigo/29_tablas_informe.py                                        # tablas LaTeX del informe desde resultados/
bash informe/compilar.sh                                                  # corre 28 y 29, convierte anexos (pandoc) y compila informe/T3_202602_G01_informe.pdf
python codigo/30_mapa_presentacion.py                                    # mapa de la cuenca y panel de firmas para la presentacion (no corre modelos)
cd informe && pdflatex T3_202602_G01_presentacion.tex && pdflatex T3_202602_G01_presentacion.tex && cd ..   # presentacion (dos pasadas)
# Parte de Andrea Gomez Mahecha (F3 suelos, modulo B, M4a/M4b, F8); renumerados 28-36 -> 31-39 al unir (D-INT1)
python codigo/31_descargar_soilgrids.py                                   # descarga SoilGrids v2.0 por WCS (6 capas hasta 2 m) a datos/soilgrids/
python codigo/32_suelos_awc_unidades.py                                   # F3: CC, PMP y AWC por unidad (0-60, 0-100, 0-200 cm)
python codigo/33_modulo_b_rosetta_darcy.py                                # modulo B: Rosetta H3, Darcy y mecanismos de escorrentia (H19)
python codigo/34_forzantes_unidades_fonce.py                              # P y ETp diarias de las 6 unidades disjuntas
python codigo/35_firmas_observadas_f8.py                                  # F8: episodios contrastantes (D-F8E) y firmas observadas
python codigo/36_modelos_m4a_m4b.py                                       # M4a y M4b reutilizando paso_m2, agregados por area (H20)
python codigo/37_almacenamientos_firmas_f8.py                             # F8/act. 4: almacenamientos en 3 episodios y firmas (H21)
python codigo/38_m4b_calibracion_y_act4.py                                # M4b: factor lambda sobre AWC (D-M4b, H22) y actividad 4
python codigo/39_f8_balances_validacion_firmas.py                         # F8: balances por episodio y firmas en validacion 2011-2022 (H23)
python codigo/28_figuras_informe.py                                       # figuras del informe desde resultados/ (no corre modelos)
python codigo/29_tablas_informe.py                                        # tablas LaTeX del informe desde resultados/
bash informe/compilar.sh                                                  # corre 28 y 29, convierte anexos (pandoc) y compila informe/T3_202602_G01_informe.pdf
python codigo/30_mapa_presentacion.py                                    # mapa de la cuenca y panel de firmas para la presentacion (no corre modelos)
cd informe && pdflatex T3_202602_G01_presentacion.tex && pdflatex T3_202602_G01_presentacion.tex && cd ..   # presentacion (dos pasadas)
python codigo/verificar_entrega.py                                         # antes de armar el ZIP
```
_Se completa a medida que se agregan scripts._

## Semillas
_Se listan aqui todas las semillas de la calibracion y la equifinalidad._

| Script | Semilla | Uso |
|---|---|---|
| `codigo/10_calibrar_m1.py` | 20261205 | evolucion diferencial de M1 (V1) |
| `codigo/13_calibrar_m2.py` | 20261206 | evolucion diferencial de M2 (V1, V2, V3, V4, KGE) |
| `codigo/18_calibrar_m2_nash.py` | 20261206 | evolucion diferencial de M2 con cascada de Nash (8 parametros, H15) |
| `codigo/20_equifinalidad_m2.py` | 42 | hipercubo latino de 2000 juegos de M2 (H17; semilla escogida por Juan) |
| `codigo/25_semillas_v1.py` | 20261211, 20261212 | robustez a la semilla de V1 de M1 y M2 (auditoria 3B.3, H3; aprobado por Juan); no reemplaza la calibracion oficial |

## Fuentes de datos
| Dato | Origen |
|---|---|
| Caudal diario San Gil y CHIRPS de contraste | CAMELS-COL (Jimenez et al.), copiado de la T1 |
| ETo Penman-Monteith (FAO-56) diaria, 6 puntos | Producto de la T2 (ERA5-Land) |
| Regiones de Voronoi de los 6 puntos | Producto de la T2 |
| IMERG mensual, pluviometros mensuales y diarios 1981-2000, BFI, geologia, tiempos de concentracion | Productos de la T1 |
| Coberturas 2022 | MapBiomas Colombia, recorte de la T1 |
| IMERG V07 diaria por dia local (UTC-5), 6 cuencas, 1998-2022 | Google Earth Engine (`NASA/GPM_L3/IMERG_V07`, 30 min) con `codigo/02_imerg_dia_local_gee.js`; `datos/imerg/` |
| Pluviometros diarios (dia pluviometrico), 8 estaciones, 1998-2022 | IDEAM, DHIME (descarga del 4 dic 2026); `datos/ideam/pluviometros/` con catalogo de coordenadas |
| SoilGrids v2.0 por capas hasta 2 m | ISRIC (250 m, 6 profundidades) agregado con `codigo/32_suelos_awc_unidades.py` (F3, Andrea Gomez Mahecha); `datos/soilgrids/` y `resultados/suelos/` |

El DEM ALOS de 12 m (31 MB) no se copia para no inflar el `.git` del ZIP; esta en la T1
(`Analisis_De_Cuenca/data/dem/dem_fonce_alos_12m.tif`, repositorio Jugomezu/hidrologia-cuenca-fonce).

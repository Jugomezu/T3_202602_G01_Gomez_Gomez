# Embalses, derivaciones y trasvases aguas arriba de San Gil (24027010)

> **Borrador IA** (Claude Opus 5.5, 2026-12-05). Pendiente de revision de Juan antes de pasar al informe.

## Conclusion

En 1998-2022 el caudal de la estacion San Gil (24027010) se puede tratar como **regimen natural**. No hay
embalses ni trasvases en la cuenca, la unica central hidroelectrica (La Cascada, ESSA) capta **aguas abajo** de la
estacion y, segun el Estudio Nacional del Agua 2022 (IDEAM), la demanda de agua de toda la subzona del Fonce es
de **1.4 m3/s** (19 mm/ano), de la que solo **0.6 m3/s** (8 mm/ano, huella hidrica azul) no vuelve al rio.
Llevado al area de la estacion, eso es **0.6-1.4 % del caudal medio** (87.9 m3/s) y **1.8-4.4 % de Q95**. Es mucho
menor que la incertidumbre de la lluvia (IMERG 2195 vs pluviometros 2469 mm/ano, ~12 %). No hace falta corregir la
serie.

## Referencias de la estacion

- San Gil 24027010, limnimetrica convencional, instalada 1955-04-15, lat 6.5467, lon -73.1281, **1113 msnm**
  (Catalogo Nacional de Estaciones del IDEAM, datos.gov.co, conjunto `hp9r-jxuu`). El punto queda a 45 m del
  borde del poligono CAMELS-COL de 2098.85 km2, en su salida.
- Caudal diario 1998-2022 (CAMELS-COL): media 87.9 m3/s, Q95 (excedido el 95 % de los dias) 28.9 m3/s,
  minimo 17.4 m3/s.

## Obras y usos revisados

| Obra o uso | Ubicacion frente a la estacion | Caudal o volumen | Anos | Efecto en Q de 24027010 | Fuente |
|---|---|---|---|---|---|
| Central La Cascada (ESSA), filo de agua, 3.2 MW | Zona urbana de San Gil, margen izquierda del Fonce; bocatoma a 1050 msnm, 63 m **por debajo** de la estacion (1113 msnm): aguas abajo | Turbina 12-16 m3/s; canal de 740 m; sin embalse | 1939, 1956, 1960 (en operacion) | Ninguno: capta y devuelve aguas abajo de la estacion. Aun si estuviera aguas arriba, devuelve el agua en ~1 km y sin almacenamiento | [1], [2] |
| Usos del agua en la subzona hidrografica 2402 Rio Fonce (2403 km2; incluye Curiti y el tramo hasta el Suarez, fuera de nuestra cuenca) | Repartidos | Demanda 45.4 millones m3/ano = 1.44 m3/s; huella hidrica azul (agua consumida que no vuelve) 18.7 millones m3/ano = 0.59 m3/s. Escalado al area de la estacion (2098.85/2403): 1.26 y 0.52 m3/s | ENA 2022 | Consumo neto: -0.6 % de la media, -1.8 % de Q95. Demanda bruta (cota superior, si nada volviera): -1.4 % y -4.4 %. IUA del ENA: 2.7 % ano medio y 7.6 % ano seco, categoria "baja" | [9] |
| Mismo dato segun la CAS (contraste) | Por microcuenca | Demanda 0.26 m3/s sin Curiti (514.2 - 252.95 l/s) | Diagnostico CAS 2025 (diapositivas) | 0.3 % de la media; da un tercio de lo que da el ENA, se usa solo como contraste | [3] |
| Acueducto de San Gil (Acuasan) | Fuentes: R. Fonce + Q. Cuchicuta (CAS) o Q. Curiti y Cuchicute (prensa 2026). Casco urbano fuera del poligono | 120-140 l/s en total | Actual | Cota superior 0.14 m3/s (0.16 % de la media) si toda saliera del Fonce aguas arriba; no se pudo ubicar la bocatoma sobre el Fonce | [3], [4] |
| Riego de Pinchote con sobrantes de La Cascada | Aguas abajo (Pinchote, fuera de la cuenca) | 60-90 l/s | Acuerdo de 1997 | Ninguno | [5] |
| Embalses | No hay. La unica represa citada (El Comun) abastece a Barichara y Villanueva, fuera de la cuenca | - | - | Ninguno | [3], [4] |
| Proyecto hidroelectrico Piedra del Sol (Isagen-HMV), filo de agua, 156 MW | Rio Fonce en Cabrera, Pinchote, San Gil y Socorro: aguas abajo | - | Licencia negada por la ANLA en 2016, confirmada en 2018; no se construyo | Ninguno | [6] |
| Pequena central sobre el rio Mogoticos | Dentro de la cuenca | - | Proyecto mencionado en 2022; no se encontro evidencia de construccion | Ninguno en 1998-2022 | [7] |
| Trasvases entre cuencas | No se encontro ninguno | - | - | Ninguno | - |

## Chequeo con el balance

Con los forzantes de la T3, E = P - q = 2332 - 1322 = 1010 mm/ano y E/ETp = 1010/1166 = 0.87: valor normal para
una cuenca humeda limitada por energia. Una derivacion grande aguas arriba restaria agua de q y la haria aparecer
como evaporacion de mas (por ejemplo, si La Cascada estuviera aguas arriba sin devolver el agua, 12 m3/s serian
unos 180 mm/ano y E/ETp pasaria a 1.02, imposible fisicamente). El balance no muestra eso.

## Por que importa (lo que pide la rubrica)

Los modelos M1, M2 y M4 son de **cuenca natural**: todo el caudal sale de lluvia menos evaporacion, pasando por
tanques. Si el caudal observado estuviera alterado, la calibracion trataria de reproducirlo igual y la unica forma
de hacerlo es torcer los parametros:

- **Embalse** aguas arriba: aplana los picos y sostiene el caudal en sequia. El modelo responderia con constantes de
  recesion mas lentas (k pequeno, tanque lento enorme) que parecen "acuifero grande" pero en realidad son la presa.
- **Derivacion** que saca agua: falta caudal todo el ano. El modelo subiria la evaporacion (LP bajo, FC grande) o
  aumentaria perdidas para "botar" esa agua, y uno concluiria que la cuenca evapora mas de lo que evapora.
- **Trasvase** que mete agua: sobra caudal. El modelo no puede crear agua; terminaria con evaporacion casi nula y
  mal ajuste en sequia.

En los tres casos el NSE o KGE puede salir bien, pero los parametros ya no describen el suelo ni el acuifero: estan
compensando una obra. Por eso la rubrica pide documentar las obras y su efecto **antes** de interpretar los
parametros calibrados. En el Fonce ese efecto es de 0.6-1.4 % del caudal medio y 2-4 % del caudal bajo, asi
que los parametros se pueden leer en terminos fisicos; las desviaciones que aparezcan hay que buscarlas en la
lluvia (que tiene ~12 % de incertidumbre) y en la estructura del modelo, no en regulacion.

## Lo que no se pudo verificar

- El registro de concesiones de la CAS (SIRH) y el registro de proyectos de generacion de la UPME no se pudieron
  consultar desde este entorno. La demanda es la estimada por el ENA 2022 para toda la subzona (no la suma de
  concesiones otorgadas); el escalado por area supone que el uso se reparte parejo, y el casco de San Gil y
  Curiti, que concentran demanda, quedan fuera de nuestra cuenca, asi que la cifra escalada es conservadora.
- La altitud del catalogo IDEAM es nominal; la posicion de La Cascada aguas abajo se apoya en la diferencia de
  63 m de cota y en que la central esta en la zona urbana, que queda fuera del poligono de la cuenca.
- No se encontro la ubicacion exacta de la bocatoma de Acuasan sobre el Fonce; se uso el caudal total del
  acueducto como cota superior.

## Fuentes

1. Superintendencia de Servicios Publicos (2020). *Evaluacion integral de prestadores ESSA 2020*, sec. 4.1.
   https://www.superservicios.gov.co/sites/default/files/inline-files/evaluacion_integral_essa_2020.pdf
2. Ballesteros, E., Lara, C., Mantilla, S. y Higuera, H. (2014). *Evaluacion tecnica y financiera para la
   ampliacion de la capacidad de generacion de la central hidroelectrica La Cascada, San Gil, Santander*. UNAB,
   sec. 1.1.1 y 2.2.1. https://repository.unab.edu.co/server/api/core/bitstreams/1fb28ec3-4f81-41fa-bd37-8d789941f96a/content
3. Vargas Tangua, F. C. (CAS) (2025-09-01). *Estado y tendencia de las condiciones socio ambientales de la cuenca
   del rio Fonce* (presentacion, tablas de oferta-demanda y abastecimiento municipal).
   https://www.unired.edu.co/images/unired/2025/septiembre_2025/slides/CAS.pdf
4. Vanguardia (2026-07-30). Hay riesgo de racionamiento en San Gil: no hay como almacenar agua.
   https://www.vanguardia.com/santander/guanenta/2026/07/30/hay-riesgo-de-racionamiento-en-san-gil-no-hay-como-almacenar-agua/
5. Vanguardia (2010-09-11). Sistema de riego para Pinchote requiere autorizacion de la ESSA.
   https://www.vanguardia.com/santander/guanenta/2010/09/11/sistema-de-riego-para-pinchote-requiere-autorizacioacuten-de-la-essa/
6. ANLA (2018-04-18). ANLA confirma negativa a proyecto hidroelectrico Piedra del Sol.
   https://www.anla.gov.co/01_anla/index.php/noticias/1169-anla-confirma-negativa-a-proyecto-hidroelectrico-piedra-del-sol
7. Vanguardia (2022-06-13). Las preocupaciones del rio Fonce, una de las joyas de San Gil.
   https://www.vanguardia.com/santander/guanenta/las-preocupaciones-del-rio-fonce-una-de-las-joyas-de-san-gil-santander-FA5310227
8. IDEAM. Catalogo Nacional de Estaciones (datos abiertos), estacion 0024027010.
   https://www.datos.gov.co/resource/hp9r-jxuu.json?codigo=0024027010
9. IDEAM. *Estudio Nacional del Agua 2022* (anexos publicados el 2024-08-23), Anexo 1 (oferta, demanda y huella hidrica por subzona) y
   Anexo 2 (indicadores hidricos), fila 2402 Rio Fonce.
   https://www.ideam.gov.co/sites/default/files/prensa/boletines/2024-08-23/anexo_1_oferta_demanda_calidad_zonas_inundables_v2.pdf
   y https://www.ideam.gov.co/sites/default/files/prensa/boletines/2024-08-23/anexo_2_indicadores_hidricos.pdf

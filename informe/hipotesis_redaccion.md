# Hipotesis H01 y H10-H18: redaccion para el informe

**Borrador IA (Claude Opus 5.5), pendiente del visto bueno de Juan.** Juan pidio (2026-12-12) pulir la redaccion de
sus hipotesis. Aqui solo se corrige la redaccion: el contenido, las predicciones y las razones son las de Juan, incluso
donde el resultado despues le dio la contra. No se agrega ninguna idea nueva.

Los textos originales, con commit antes de cada experimento, siguen sin cambios en `hipotesis/` y en
`informe/textos_juan/`: son la evidencia de que las hipotesis se escribieron antes (3B.1). En el informe va esta
redaccion marcada `\borradorIA` hasta que Juan la apruebe, con referencia al original.

---

## H01. M1: calibracion en A (1999-2010) y validacion en B (2011-2022)

- **Prediccion.** Esperamos que la capacidad del tanque, Sc, sea relativamente grande, y que k quede entre 75 % y 80 %.
- **Razon.** Sc: el 36 % de la cuenca tiene bosque, con raices profundas que guardan agua. k: es una cuenca montanosa,
  de pendientes altas y posiblemente con suelo rocoso e impermeable en la parte alta, lo que acelera la respuesta; no
  esperamos un k mayor porque las zonas de bosque pueden almacenar agua.
- **Criterio de cambio de idea.** No se escribio antes de correr.

## H10. M2 V1: calibracion en A con NSE y validacion en B

- **Parametros.** Esperamos un FC grande, sin pasar de 600 mm, por la amplia cobertura de bosque y pastos. Esperamos
  beta menor que 1, lo que favorece que el agua salga como caudal antes que como evaporacion; lo respalda el BFI de 0.59,
  que indica que los tanques sueltan el agua de forma muy paulatina. Esperamos k1 rapido, porque en una cuenca de
  pendientes altas las crecidas deben ser muy rapidas, y k2 lento, para sostener ese BFI. Esperamos PERC alto, porque
  tambien contribuye a un BFI alto, y LP bajo.
- **Almacenamientos.** Despues de un aguacero en epoca humeda, el primer tanque en reaccionar seria U. L seria el que
  mas tarda en vaciarse; en una cuenca tan humeda puede que nunca se vacie, como lo corrobora que el rio nunca se seca.
- **Evapotranspiracion.** La ET real estara casi siempre limitada por energia, porque la cuenca es muy humeda. Esperamos
  que se separe mas de la ETp en los meses secos: diciembre, enero y febrero.
- **Desempeno.** M2 le ganara a M1, sobre todo en los picos de caudal, que M1 siempre subestimaba, porque M2 tiene el
  tanque U para producirlos. Esperamos un NSE en B entre 0.75 y 0.8.
- **Criterio de cambio de idea.** Si M2 sigue sin poder reproducir los picos de caudal.

## H11. M2 V2: calibracion en B con NSE y validacion en A

- **Prediccion.** Los parametros no cambiaran al calibrar con el otro bloque: el modelo sera robusto y el NSE de
  validacion sera practicamente igual al de V1.
- **Razon.** Los dos bloques tienen varios anos Nino y varios anos Nina, asi que estan balanceados.
- **Criterio de cambio de idea.** Si algun parametro de V2 se sale de +-20 % del de V1, o si el NSE en A se aleja mas de
  0.05 del NSE en B de V1.

## H12 y H13. M2 V3 y V4: calibracion en anos humedos y en anos secos (terciles de P anual, enunciado 5.1)

- **Prediccion.** Ninguna de las dos calibraciones sera muy buena, pero la de anos humedos (V3) sera mejor, porque
  entrena al modelo para predecir mejor los picos. Esperamos un NSE de validacion de alrededor de 0.5 en V3 y 0.4 en V4.
  Cuando el modelo ve solo anos secos, FC saldra mucho menor y LP mas alto.
- **Razon.** En anos secos el modelo necesita frenar mas la evapotranspiracion para sostener el caudal, y eso lo hace
  con un LP mas alto.
- **Criterio de cambio de idea.** Si el NSE de V3 o de V4 sale mayor que 0.7, o si una sale mucho mejor que la otra
  (diferencia de NSE mayor que 0.2).

## H14. M2 calibrado con KGE en A y evaluado en B

- **Prediccion.** Con KGE los picos seran mas parecidos en tamano a los reales, pero habra mas falsos positivos. Frente
  a V1, en B el NSE sera menor y el KGE mayor. El parametro que agranda los picos es k1.
- **Razon.** KGE exige que la variabilidad simulada iguale a la observada, mientras que NSE tiende a achatarla; los
  falsos positivos los castiga mas el NSE.
- **Criterio de cambio de idea.** Si k1 no sale mayor que en V1.

## H15. M2 con y sin cascada de Nash sobre la escorrentia rapida

- **Prediccion.** El retardo medio de la cascada, n*k, estara alrededor de medio dia. Los picos podrian bajar aun mas y
  perder precision. El NSE cambiara muy poco frente a M2 sin cascada. k1 aumentara, porque la cascada asume parte de su
  trabajo de amortiguar.
- **Contexto.** El tiempo de concentracion de la T1, con pendiente medida, es de 4 a 10 horas, menos de un dia.
- **Criterio de cambio de idea.** Si los picos quedan mas cerca del observado que sin cascada (por encima del 54 % del
  observado), o si la calibracion da un n*k mayor de un dia.

## H16. Sensibilidad de M2 (V1, sin recalibrar) y comparacion con M1 (enunciado 6.2)

- **Lluvia.** Con P +10 %, q subira mas de 10 %: la elasticidad sera mayor que 1. La ET ya esta limitada por energia, asi
  que el agua adicional no aumenta la ET; como q = P - ET, todo el aumento pasa al caudal.
- **Evapotranspiracion potencial.** Con ETp +10 %, la evaporacion real no sube 10 %; el efecto es menor, porque E es
  solo una fraccion de la ETp.
- **Almacenamientos.** El tanque que primero siente el cambio de P, en proporcion, es U.
- **Parametros.** Con FC -50 % cambiara mas Q5 y la ET bajara, porque habra menos agua disponible en los momentos secos.
  k1 mueve mas los picos y k2 mas el flujo base.
- **Humedad inicial.** Con SM inicial al 90 % de FC, una tormenta producira mas caudal: el suelo esta casi lleno, no
  puede guardar mucha mas agua y el exceso se va como q.
- **M1 frente a M2.** En M1 toda el agua almacenada esta disponible para la ET, mientras que en M2 solo puede evaporarse
  el agua de SM. Por eso M1 puede amortiguar un aumento de P subiendo la ET; M2 tambien, pero como solo una fraccion de su
  almacenamiento puede evaporarse, tiene menos capacidad de hacerlo.
- **Criterio de cambio de idea.** (1) Si la elasticidad de q a P sale menor o igual a 1. (2) Si q cambia igual o mas
  con ETp +-10 % que con P +-10 %. (3) Si con FC -50 % cambia mas Q95 que Q5, o si la ET sube.

## H17. Equifinalidad de M2 (enunciado 6.3)

- **Metodo.** 2000 juegos de parametros por hipercubo latino (semilla 42). Un juego es aceptable si su NSE de
  calibracion queda a menos de 0.06 del optimo de V1: la diferencia entre V1 y V2 ya fue de 0.04, y se da un margen.
- **Prediccion.** Pasaran pocos juegos, porque hay muchas combinaciones posibles y muchas deben dar resultados absurdos.
  El parametro que mas variara sera FC, compensado con cambios en otros parametros. La envolvente mas angosta sera la de
  q, porque es la variable que se optimiza; la ET depende sobre todo de q, que debe ajustar bien, y de P, que es un dato
  de entrada. Por eso las envolventes mas anchas seran las de SM, compensadas por otros parametros.
- **Criterio de cambio de idea.** (1) Si pasan muchos juegos, mas del 10 % de los 2000. (2) Si FC no es el parametro
  que mas varia, o si no aparece ninguna correlacion entre FC y otro parametro.

## H18. Firmas hidrologicas (seccion 6.1): observado contra M1 V1, M2 V1 y M2 con Nash

- **Picos.** Aunque la calibracion con NSE empuja a los modelos a ajustar los picos (el error de cada dia se eleva al
  cuadrado, asi que los dias de crecida dominan), los caudales maximos simulados quedaran por debajo de los observados y
  los picos se veran mas anchos. Los modelos reciben un solo valor de lluvia por dia, promediado en toda la cuenca: un
  aguacero corto e intenso llega diluido en el tiempo y en el espacio, y los eventos extremos cortos no se pueden
  reproducir.
- **Caudales bajos.** Seran los menos precisos en terminos relativos, porque con NSE los errores pequenos casi no pesan.
  En algunos periodos podrian quedar por encima del observado, porque los tanques se vacian a una tasa casi constante.
- **Ciclo mensual.** Los mayores errores estaran en los meses de mas caudal, que van un mes detras de los de mas lluvia.
  En los meses secos el error sera menor, porque los tanques le dan al modelo resiliencia frente a esas condiciones.
- **Recesiones y flujo base.** M2 puede reproducir la recesion gracias a sus dos tanques: U se encarga de la descarga
  rapida y L de la lenta. El filtro aplicado al caudal de M2 dara un BFI cercano al observado (0.59).
- **Criterio de cambio de idea.** Si en los meses secos el modelo falla con una magnitud parecida a la de los meses
  humedos, o si el BFI de M2 supera 0.7.
- **Interpretacion despues del resultado.** En enero M2 da menos caudal que el rio: su tanque lento se vacia mas rapido
  que la cuenca, y al llegar enero le queda menos agua. En la cuenca real el agua que sostiene el rio en temporada seca
  se guarda en las cuarzoarenitas y en las rocas metamorficas fracturadas; un tercer tanque, mas lento, que represente el
  agua almacenada en la roca podria corregirlo. En septiembre M2 da mas caudal que el rio: despues de los meses menos
  lluviosos de junio a agosto, las primeras lluvias se van a recargar la humedad del suelo, pero el suelo del modelo
  casi no se seca, no se las "chupa" y las manda al rio.

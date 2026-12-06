# T3_202602_G01_Gomez_Gomez (Tarea 3 de Hidrologia)

Simulacion continua diaria lluvia-caudal del rio Fonce en San Gil con modelos conceptuales de tanques
(M1 embalse lineal, M2 HBV simplificado, M4a/M4b HBV semidistribuido, cascada de Nash). Ver `README.md`.

## Reparto de trabajo por modelo

Tres subagentes en `.claude/agents/`:

| Agente | Modelo | Para que |
|---|---|---|
| `opus-analyst` | Opus | Estructura de los modelos y sus ecuaciones, diseno de la calibracion y la equifinalidad, pruebas fisicas, errores sin causa clara, interpretar metricas y decidir si cambian una conclusion |
| `sonnet-builder` | Sonnet | Escribir y correr los scripts numerados, figuras, tablas, actualizar `decisiones.md` y el informe con resultados ya decididos, commit y push |
| `haiku-runner` | Haiku | Revisiones masivas de solo lectura: archivos de `resultados/`, SHA-256 de `datos/`, `verificar_entrega.py`, buscar referencias, resumir logs |

- Si la sesion ya corre en Opus, el razonamiento dificil lo hace ella misma.
- Delegar solo tareas autocontenidas de mas de unos pocos pasos; lo rapido se hace directo.
- Cada encargo lleva rama, scripts, que cuenta como terminado y las decisiones ya tomadas.
- Flujo tipico: decidir metodo (Opus) -> programar y correr (Sonnet) -> verificar salidas (Haiku) -> interpretar (Opus).

## Estilo de codigo: que Juan lo pueda leer y defender

- Una ecuacion por linea, con su referencia en un comentario (por ejemplo `# ec. 4.2, humedad del suelo HBV`).
- Unidades en los nombres: `q_mm_dia`, `area_km2`, `k_dias`; nunca `q`, `a`, `k` sueltos.
- Pasos intermedios con nombre en vez de cadenas largas, para poder imprimir o revisar cualquier valor.
- Ciclos simples (`for t in range(n_dias)`) para el paso de tiempo de los tanques, como se escriben las ecuaciones.
- Comentarios que explican la hidrologia (por que existe el paso), no lo que hace Python.
- Nada de trucos sin explicar: si una llamada de libreria hace algo no obvio (`differential_evolution`,
  `groupby().transform`), un comentario dice en palabras simples que hace.
- Funciones cortas que corresponden a partes del modelo (`paso_suelo`, `paso_respuesta`, `cascada_nash`).

## Reglas del enunciado que todo agente cumple

- **Hipotesis (3B.1):** las escribe el equipo en `hipotesis/` con commit ANTES del experimento. Claude no las
  propone ni las redacta.
- **Parametros:** los rangos van en `parametros/rangos_MN.csv` con commit antes de la primera calibracion que los use.
- **Auditoria (3B.3):** la hace una sesion distinta de la que programo.
- **Bitacora de IA (3B.4):** cada uso agrega una fila a `ia/bitacora_ia.md`. En "Herramienta y modelo" se anotan
  todos los modelos usados, subagentes incluidos (por ejemplo "Claude Opus 5.5; subagentes Sonnet y Haiku").
- **Decisiones:** cada una en `informe/decisiones.md` (codigo D-..., fecha, quien decide, razon). Las de metodo las
  decide Juan: se le presentan opciones con su consecuencia y una recomendacion.
- **Entrega:** sin rutas absolutas en `codigo/`, nombres ASCII sin espacios, sin credenciales; cada archivo de
  `datos/` con su `.meta.json` (origen, fecha, SHA-256). Semillas de calibracion listadas en `README.md`.
  `CLAUDE.md` y `.claude/` si van en el ZIP como transparencia del uso de IA (D-IA1); `temp/` no va.
- Dia local (UTC-5). Texto del proyecto y mensajes de commit en espanol.

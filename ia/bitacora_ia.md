# Bitacora de uso de IA (3B.4)

Herramienta: Claude (Anthropic), Claude Code en proyecto de claude.ai. Una fila por uso.

| Fecha | Quien | Herramienta y modelo | Que se pidio | Que se verifico y como | Resultado (aceptado, corregido, rechazado) |
|---|---|---|---|---|---|
| 2026-12-04 | Juan | Claude Opus 5.5 | Estructura de la entrega de la T3, copia de insumos de T1 y T2 con SHA-256 y adaptacion de `verificar_entrega.py` | _Pendiente: revisar que los SHA-256 coinciden con los de la T2 y correr el verificador_ | _Pendiente_ |
| 2026-12-04 | Juan | Claude Opus 5.5 (con Claude in Chrome) | Descargar de DHIME la lluvia diaria 1998-2022 de las 8 estaciones y depurarla (`codigo/01_pluviometros_diarios.py`) | La suma diaria de cada mes completo coincide con el total mensual de la T1 (0 meses distintos, verificado en el script); medias anuales comparadas con la T1 | D-PL1 aceptada por Juan tras dos controles (mensual vs dias publicados; lluvia de vecinas en los dias rellenados). D-PL3: Juan saca Pueblo Viejo. D-PL2: Juan deja los aguaceros aislados y pide reemplazar las rachas por el promedio del mes |
| 2026-12-05 | Juan | Claude Opus 5.5 (con Claude in Chrome) | Script de GEE para IMERG V07 de 30 min sumada por dia local sobre las 6 cuencas (`codigo/02_imerg_dia_local_gee.js`), exportacion y validacion (`codigo/03_imerg_diaria.py`) | 9131 dias x 6 cuencas, 48 imagenes por dia, sin vacios; suma mensual vs IMERG mensual de la T1: razon 0.979-0.998 y r 0.987-0.996 | _Pendiente: revision de Juan_ |
| 2026-12-05 | Juan | Claude Opus 5.5 | Configurar subagentes por modelo (Opus, Sonnet, Haiku) en `.claude/agents/` y reglas del proyecto en `CLAUDE.md` | Las reglas copian las del enunciado ya escritas en el repositorio (3B.1, 3B.3, 3B.4) y las de `verificar_entrega.py` | _Pendiente de revision de Juan_ |

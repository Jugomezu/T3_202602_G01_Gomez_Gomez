# Pendientes para cuando Andrea Gomez Mahecha suba su parte (M4a, M4b, suelos, modulo B)

Lista de trabajo del equipo (Juan, 13 dic). Se revisa apenas ella suba su rama; al terminar cada punto se marca [x].
Este archivo es interno: no va en el ZIP de entrega.

## Homogenizar lo ya aprobado con M4
- [x] **3A.1 Arquitectura** (`informe/arquitectura_3A1.md`, aprobada por Juan 13 dic): agregar columna M4a/M4b
      (que paso reutiliza, ciclo por unidad, donde se pondera por area) y verificar las cuatro reglas en su codigo
      (paso sin Q observado, mismo simulador en calibracion y validacion, estados guardados, balance aparte).
- [x] **Tabla proceso-ecuacion** (`informe/tabla_proceso_ecuacion.md` y su artifact): filas de M4.
- [x] **Tabla balance-codigo** (`informe/tabla_balance_codigo.md`): balance por unidad y agregado, con lineas de codigo.
- [x] **Pruebas fisicas 3A.4** (`codigo/22_tabla_pruebas_fisicas.py`): agregar la prueba «unidades identicas
      reproducen M2» y las que ella haya hecho.
- [x] **Esquemas** (`codigo/21_esquemas_m1_m2nash.py`): esquema de M4a/M4b en `figuras/esquema_m4` (13 dic).
- [x] **ET contra balance, seccion 2** (`codigo/23_et_modelos_vs_balance.py`): agregar M4a y M4b.
- [x] **Tabla de insumos, seccion 2**: suelos (CC, PMP, textura, profundidad, fuente).
- [x] Mismo estilo de codigo (CLAUDE.md), nombres con unidades, scripts numerados sin chocar con 01-28.

## Hipotesis de comparacion de modelos (6.4)
- [x] Revisar si ella escribio hipotesis M2-M4a-M4b con commit ANTES de correr M4.
      Si si: se deja la suya. Si no: Juan formula las suyas antes de ver resultados (preguntas a-d del 10 dic)
      y se contrastan con lo que ella haya corrido.

## Recomendacion final
- [ ] Elegir el modelo recomendado cuando existan M4a/M4b (Juan, 13 dic: esperar a M4). Hoy el mejor en validacion es M2 con Nash
      (NSE B 0.666 vs M2 V1 0.650 y M1 0.60; KGE 0.72; ET coherente con el balance).

## Lo que es de ella y hay que verificar que exista
- [x] 3A.5: como se reutiliza el paso y como se pondera por area.
- [x] Modulo B (act. 2, 3 y 6 de 6.0A) e hipotesis del modulo en `hipotesis/`.
- [x] Episodios (F8).

## Despues de unir
- [ ] Extender la auditoria 3B.3 (`codigo/24_auditoria_3B3.py`) a M4 (la hace una sesion distinta de la que programo).
- [ ] Revisar y fusionar el informe (PR 6) y la presentacion (PR 7) solo cuando ella entregue (Juan, 13 dic).
- [ ] Informe LaTeX (PR 6): llenar los \hueco{} de M4 y modulo B.
- [ ] Presentacion (PR 7): reemplazar las diapositivas de relleno de ella.
- [ ] Unir su rama a main y actualizar el tablero y el documento de trabajo.
- [ ] Correr `codigo/verificar_entrega.py` y armar el ZIP (sin este archivo ni temp/).
- [x] Bitacora de IA y decisiones de ella en `ia/bitacora_ia.md` e `informe/decisiones.md`.

## Estado al unir (13 dic, hilo «Integrar la parte de Andrea», PR 8)
- H20 de ella (M2 vs M4a vs M4b) con commit antes de correr: se queda la suya.
- Esquema de M4 en el estilo de 21: no se hizo (la figura de unidades `resultados/suelos/fig_mapa_unidades_awc.png` lo cubre).
- Bitacora de IA: ella no dejo registro de uso de IA en su rama; falta que lo diga ella (3B.4).
- Decisiones de ella (D9, D-MB1, D-F8E, D-M4b) ya en `informe/decisiones.md`; las de la union son D-INT1 y D-INT2.

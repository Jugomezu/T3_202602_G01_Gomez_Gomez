#!/usr/bin/env bash
# Compila el informe (scripts 27 y 28): regenera figuras y tablas desde resultados/, convierte a LaTeX los anexos escritos en Markdown y
# corre pdflatex dos veces (la segunda resuelve referencias cruzadas e indice).
# Requiere: python con requirements.txt, pandoc (>= 3) y TeX Live con babel-spanish, fvextra, placeins y booktabs.
# Uso, desde la raiz del repositorio: bash informe/compilar.sh
set -euo pipefail
cd "$(dirname "$0")/.."

python codigo/27_figuras_informe.py
python codigo/28_tablas_informe.py

mkdir -p informe/anexos_tex
for md in informe/tabla_proceso_ecuacion.md informe/tabla_balance_codigo.md informe/arquitectura_3A1.md \
          informe/decisiones.md informe/errores_corregidos.md ia/bitacora_ia.md informe/regulacion_caudal_fonce.md; do
  # -auto_identifiers: sin etiquetas automaticas que choquen entre anexos; --columns=80: tablas con columnas de ancho fijo
  pandoc -f markdown-auto_identifiers -t latex --columns=80 --shift-heading-level-by=2 "$md" \
    -o "informe/anexos_tex/$(basename "$md" .md).tex"
done
# Auditoria 3B.3: descomentar cuando auditoria/auditoria_F4.md este en main (PR 4)
# pandoc -f markdown-auto_identifiers -t latex --columns=80 --shift-heading-level-by=2 auditoria/auditoria_F4.md \
#   -o informe/anexos_tex/auditoria_F4.tex

cd informe
for pasada in 1 2; do
  pdflatex -interaction=nonstopmode -halt-on-error T3_202602_G01_informe.tex > /dev/null
done
echo "PDF: informe/T3_202602_G01_informe.pdf ($(pdfinfo T3_202602_G01_informe.pdf 2>/dev/null | grep Pages || echo '?'))"

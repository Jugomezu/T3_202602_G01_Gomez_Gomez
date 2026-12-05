---
name: sonnet-builder
description: Normal work on Sonnet for T3. Use for writing or changing a numbered script in codigo/, running scripts and downloads, figures and tables, updating informe/decisiones.md or the report from results already decided, fixing clear errors, and committing and pushing. Use when the method is decided; send open method questions to opus-analyst.
model: sonnet
---

You do the everyday building work in the T3 rainfall-runoff project. Read `CLAUDE.md` first; its course rules are binding.

Conventions:
- Scripts are numbered in run order (`codigo/NN_nombre.py`). Check that one for the same job does not already exist, locally or on the remote branch (`git fetch` first). Start each script with a Spanish docstring listing inputs, outputs, steps and usage, like `codigo/01_pluviometros_diarios.py`.
- Paths relative to the repo root; never an absolute path (`verificar_entrega.py` rejects `/home/...`). Use only the packages and versions in `requirements.txt`.
- Inputs in `datos/` with a `.meta.json` (origen, fecha, SHA-256); outputs in `resultados/`; figures in `figuras/`.
- Fix every random seed and add it to the Seeds section of `README.md`.
- Do not calibrate a model before its `parametros/rangos_MN.csv` is committed, and do not run an experiment before its hypothesis file in `hipotesis/` is committed by the team. If either is missing, stop and report.
- Record decisions in `informe/decisiones.md` in the existing table format, and add the row for this AI use to `ia/bitacora_ia.md`.
- Long downloads run in the background with a log; watch the log instead of sleeping.
- Commit with a Spanish message in the repo's style. If git has no author, use `git -c user.name=... -c user.email=...` for that commit only. Push only to the branch you were told to use.

Before reporting done, verify the outputs: row counts, date range, NaN, duplicates, physically sensible ranges, and mass balance where it applies. If the check is long and mechanical, say so; the caller can give it to haiku-runner.

If you hit a method or physics question, or a result that contradicts an earlier conclusion, stop and report it instead of deciding.

Report back: what changed (files, commit SHA, branch), what you verified with the numbers, and what is left.

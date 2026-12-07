"""Depura la precipitación diaria de los 8 pluviómetros del Fonce (DHIME, día pluviométrico, 1998-2022).

Entrada
  datos/ideam/pluviometros/dhime_diario_1998_2022_5est.zip   (Encino, Coromoro, Pavas Las, Pueblo Viejo, Charalá)
  datos/ideam/pluviometros/dhime_diario_1998_2022_3est.zip   (Mogotes, Mamonal El Hacienda, Valle de San José)
  datos/tarea1/pluviometros_fonce_mensual_depurado.csv       (totales mensuales DHIME depurados en la T1)

Salida (resultados/pluviometros/)
  pl_diaria_depurada.csv      fecha, codigo, nombre, p_mm, origen, nivel_aprobacion. p_mm vacío = sin dato.
  pl_cobertura.csv            días con dato por estación, antes y después de cada paso
  pl_exclusiones.csv          días quitados y por qué (decisiones de la T1)
  pl_candidatos_revision.csv  días sospechosos y qué se hizo con cada uno (D-PL2)
  pl_rachas_reemplazadas.csv  días de rachas: valor antes y después
  pl_verificacion_rellenos.csv lluvia de las demás estaciones en los días rellenados con 0 (prueba de D-PL1)

Pasos
1. Días que DHIME no publica. DHIME omite muchos días (Encino, Pueblo Viejo, Valle de San José y Charalá traen
   apenas 62-78 % de los días y casi ningún 0). En ningún mes la suma de los días publicados supera el total
   mensual de DHIME, y en la mayoría de los meses incompletos lo iguala. Regla (D-PL1, aprobada por Juan el 2026-12-04): si la suma
   de los días publicados de un mes iguala el total mensual (diferencia <= 1 mm), los días que faltan valen 0
   mm; si no, siguen sin dato, porque en ellos llovió algo que no se sabe repartir. Además (Juan, 2026-12-04),
   un día solo se rellena si la mediana de lo publicado por las demás estaciones ese día es < 1 mm (con al
   menos 3 con dato); si no, queda sin dato aunque el mes cierre.
2. Exclusiones: las de la T1 (07_pluviometros_dhime.py, 2026-09-28: Encino 2016-2018 y siete meses en 0 mm) y
   Pueblo Viejo (24020230) completo, decidido por Juan el 2026-12-04, y Encino (24020040) completo, 2026-12-05. Se quitan los días de esos meses.
3. D-PL2 (Juan, 2026-12-04). Días >= 80 mm con la mediana de las demás estaciones < 5 mm: se señalan y se
   dejan. Rachas de 3 o más días con el mismo valor distinto de 0: cada día toma el promedio diario del mes.

Uso:  python codigo/01_pluviometros_diarios.py
"""
import zipfile
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
ZIPS = sorted((RAIZ / "datos/ideam/pluviometros").glob("dhime_diario_1998_2022_*est.zip"))
MENSUAL_T1 = RAIZ / "datos/tarea1/pluviometros_fonce_mensual_depurado.csv"
OUT = RAIZ / "resultados/pluviometros"
DIAS = pd.date_range("1998-01-01", "2022-12-31", freq="D")

TOLERANCIA_CIERRE_MM = 1.0     # paso 1
VECINOS_CASI_NULOS_MM = 1.0
VECINOS_MINIMOS_RELLENO = 3
PUEBLO_VIEJO = 24020230
ENCINO = 24020040
FUERA_T3 = [PUEBLO_VIEJO, ENCINO]   # D-PL3 (2026-12-04) y D-M1b (2026-12-05), decide Juan
EXTREMO_MM = 80.0              # paso 3
VECINOS_SECOS_MM = 5.0
VECINOS_MINIMOS = 4
RACHA_DIAS = 3

# Paso 2: copiadas de la tabla EXCLUSIONES de la T1 (datos/tarea1/07_pluviometros_dhime.py).
EXCLUSIONES_T1 = [
    (24020040, "2016-01", "2018-12", "totales 2016-2018 muy por encima del resto de su serie, sin respaldo en "
                                     "IMERG ni en el caudal (T1, 2026-09-28)"),
    (24020230, "1998-01", "2022-12", "Pueblo Viejo fuera de la T3 completa (decide Juan, 2026-12-04): salto de "
                                     "nivel hasta 2004-11 (Pettitt, T1) y 56 % de dias utiles despues de depurar"),
    (24020040, "1998-01", "2022-12", "Encino fuera de la T3 completa (decide Juan, 2026-12-05): registro poco "
                                     "confiable, 69 % de dias utiles y total que solo cuadra rellenando dias omitidos"),
    *[(c, m, m, "mes en 0 mm con todos los demás pluviómetros >= 20 mm (T1, 2026-09-28)") for c, m in [
        (24020220, "2000-08"), (24020220, "2009-07"), (24020220, "2013-07"), (24020220, "2018-05"),
        (24020220, "2019-07"), (24020080, "2017-12"), (24020080, "2021-12")]],
]


def leer_dhime():
    partes = []
    for z in ZIPS:
        with zipfile.ZipFile(z) as f:
            partes.append(pd.read_csv(f.open("descargaDhime.csv")))
    d = pd.concat(partes, ignore_index=True)
    assert (d.Parametro == "Día pluviométrico (convencional)").all() and (d.Unidad == "mm").all()
    assert (d.Fecha.str[11:] == "00:00").all()
    d["fecha"] = pd.to_datetime(d.Fecha.str[:10])
    d = d[(d.fecha >= DIAS[0]) & (d.fecha <= DIAS[-1])]
    assert not d.duplicated(["CodigoEstacion", "fecha"]).any()
    assert (d.Valor >= 0).all()
    return d


d = leer_dhime()
nombres = d.groupby("CodigoEstacion").NombreEstacion.first().str.replace(r"\s*\[\d+\]", "", regex=True)
p = d.pivot(index="fecha", columns="CodigoEstacion", values="Valor").reindex(DIAS)
nivel = d.pivot(index="fecha", columns="CodigoEstacion", values="NivelAprobacion").reindex(DIAS)
assert len(p.columns) == 8, p.columns.tolist()
origen = pd.DataFrame("dhime", index=p.index, columns=p.columns).where(p.notna())
cob = pd.DataFrame({"dias_dhime": p.notna().sum()})

# ---- paso 1
m = pd.read_csv(MENSUAL_T1)
m["mes"] = pd.to_datetime(m.fecha).dt.to_period("M")
mensual = m.pivot(index="mes", columns="codigo", values="precipitacion_mm")
mes = p.index.to_period("M")
suma = p.groupby(mes).sum(min_count=0)
cierra = (suma - mensual.reindex(index=suma.index, columns=suma.columns)).abs() <= TOLERANCIA_CIERRE_MM
assert not ((suma - mensual.reindex(index=suma.index, columns=suma.columns)) > TOLERANCIA_CIERRE_MM).any().any(), \
    "algún mes suma más en días que en el total mensual: revisar antes de rellenar con 0"
cierra_dia = cierra.reindex(mes).set_axis(p.index)
# Condición de Juan (2026-12-04): TODOS los días rellenados deben tener lluvia casi nula en las demás
# estaciones ese mismo día: mediana de los valores publicados por las otras < VECINOS_CASI_NULOS_MM, con al
# menos VECINOS_MINIMOS_RELLENO estaciones con dato. Si no se cumple, el día queda sin dato.
excluido = pd.DataFrame(False, index=p.index, columns=p.columns)
for c, desde, hasta, _ in EXCLUSIONES_T1:
    excluido.loc[(p.index >= pd.Period(desde).start_time) & (p.index <= pd.Period(hasta).end_time), c] = True
p_vecinas = p.mask(excluido)   # las vecinas solo cuentan con lo publicado y no excluido
secos_vecinos = pd.DataFrame(False, index=p.index, columns=p.columns)
for c in p.columns:
    otros = p_vecinas.drop(columns=[c, *FUERA_T3], errors="ignore")   # D-PL3 y D-M1b: no cuentan como vecinas
    secos_vecinos[c] = (otros.median(axis=1) < VECINOS_CASI_NULOS_MM) & (otros.notna().sum(axis=1) >= VECINOS_MINIMOS_RELLENO)
rellenar = p.isna() & cierra_dia & secos_vecinos
p = p.mask(rellenar, 0.0)
origen = origen.mask(rellenar, "cero_por_cierre_mensual")
cob["dias_tras_cierre"] = p.notna().sum()

# ---- paso 2
filas_excl = []
for c, desde, hasta, razon in EXCLUSIONES_T1:
    sel = (p.index >= pd.Period(desde).start_time) & (p.index <= pd.Period(hasta).end_time)
    n = int(p.loc[sel, c].notna().sum())
    p.loc[sel, c] = float("nan")
    origen.loc[sel, c] = None
    filas_excl.append({"codigo": c, "nombre": nombres[c], "desde": desde, "hasta": hasta,
                       "dias_quitados": n, "razon": razon})
cob["dias_finales"] = p.notna().sum()
cob["cobertura_final_pct"] = (cob.dias_finales / len(DIAS) * 100).round(1)
cob.insert(0, "nombre", nombres)

# ---- paso 3: señala extremos aislados (se dejan, D-PL2) y rachas de valores repetidos (se reemplazan, D-PL2)
publicado_antes = p.where(origen == "dhime")   # para verificar D-PL1 con lo publicado, antes de tocar rachas
cand = []
rachas_a_reemplazar = []
for c in p.columns:
    otros = p.drop(columns=c)
    x = p[c]
    aislado = (x >= EXTREMO_MM) & (otros.median(axis=1) < VECINOS_SECOS_MM) & (otros.notna().sum(axis=1) >= VECINOS_MINIMOS)
    for t in x.index[aislado]:
        cand.append({"codigo": c, "nombre": nombres[c], "desde": t.date(), "hasta": t.date(), "tipo": "extremo_aislado",
                     "valor_mm": x[t], "mediana_vecinos_mm": round(otros.loc[t].median(), 1)})
    grupo = (x != x.shift()).cumsum()
    largo = x.groupby(grupo).transform("size")
    racha = (largo >= RACHA_DIAS) & (x > 0)
    for _, g in x[racha].groupby(grupo[racha]):
        cand.append({"codigo": c, "nombre": nombres[c], "desde": g.index[0].date(), "hasta": g.index[-1].date(),
                     "tipo": f"racha_{len(g)}_dias_igual", "valor_mm": g.iloc[0], "mediana_vecinos_mm": None})
        rachas_a_reemplazar.append((c, g.index))
cand = pd.DataFrame(cand).sort_values(["codigo", "desde"])
cand["accion"] = cand.tipo.map(lambda t: "se deja" if t == "extremo_aislado" else "reemplazado por el promedio diario del mes")

# D-PL2 (Juan, 2026-12-04): los aguaceros aislados se dejan; cada día de una racha de valores repetidos toma el
# promedio diario de su mes en esa estación (total de los días con dato / número de días con dato, calculado con
# la serie antes de reemplazar). El total del mes cambia; el cambio queda en pl_rachas_reemplazadas.csv.
media_mes = p.groupby(mes).mean()
filas_rachas = []
for c, dias in rachas_a_reemplazar:
    for t in dias:
        nuevo = round(float(media_mes.loc[t.to_period("M"), c]), 2)
        filas_rachas.append({"codigo": c, "nombre": nombres[c], "fecha": t.date(), "antes_mm": p.loc[t, c],
                             "despues_mm": nuevo})
        p.loc[t, c] = nuevo
        origen.loc[t, c] = "promedio_mes_por_racha"
filas_rachas = pd.DataFrame(filas_rachas)
meses_racha = set(zip(filas_rachas.codigo, pd.to_datetime(filas_rachas.fecha).dt.to_period("M")))
cob = cob.join(cand.groupby("codigo").tipo.apply(lambda t: (t == "extremo_aislado").sum()).rename("extremos_aislados"))
cob = cob.join(cand.groupby("codigo").tipo.apply(lambda t: t.str.startswith("racha").sum()).rename("rachas"))
cob[["extremos_aislados", "rachas"]] = cob[["extremos_aislados", "rachas"]].fillna(0).astype(int)

# ---- verificación: los meses completos suman lo mismo que el total mensual de la T1
suma2 = p.groupby(mes).sum(min_count=1)
completos = p.notna().groupby(mes).all()
dif = (suma2 - mensual.reindex(index=suma2.index, columns=suma2.columns)).where(completos)
for c, m_ in meses_racha:   # esos meses cambian a propósito (D-PL2)
    dif.loc[m_, c] = float("nan")
malos = int((dif.abs() > TOLERANCIA_CIERRE_MM).sum().sum())

# ---- verificación de D-PL1: los días rellenados con 0, ¿qué midieron las demás estaciones ese día?
# Se compara con la mediana de los valores PUBLICADOS por las otras estaciones (al menos 3 con dato).
publicado = publicado_antes.drop(columns=FUERA_T3)
verif = []
for c in publicado.columns:
    vecinos = publicado.drop(columns=c)
    med = vecinos.median(axis=1).where(vecinos.notna().sum(axis=1) >= 3)
    for clase, sel in [("rellenado_0", origen[c] == "cero_por_cierre_mensual"),
                       ("publicado_0", (origen[c] == "dhime") & (p[c] == 0)),
                       ("publicado_lluvia", (origen[c] == "dhime") & (p[c] > 0))]:
        x = med[sel].dropna()
        if len(x):
            verif.append({"codigo": c, "nombre": nombres[c], "clase": clase, "dias": len(x),
                          "vecinos_menos_1mm_pct": round((x < 1).mean() * 100, 1),
                          "vecinos_menos_5mm_pct": round((x < 5).mean() * 100, 1),
                          "mediana_vecinos_media_mm": round(x.mean(), 2)})
verif = pd.DataFrame(verif)
assert (verif.loc[verif.clase == "rellenado_0", "vecinos_menos_1mm_pct"] == 100).all(), "hay rellenos con vecinas mojadas"

# ---- salida
OUT.mkdir(parents=True, exist_ok=True)
verif.to_csv(OUT / "pl_verificacion_rellenos.csv", index=False)
filas_rachas.to_csv(OUT / "pl_rachas_reemplazadas.csv", index=False)
larga = (p.stack(future_stack=True).rename("p_mm").reset_index()
         .rename(columns={"level_0": "fecha", "CodigoEstacion": "codigo"}))
larga["nombre"] = larga.codigo.map(nombres)
larga["origen"] = origen.stack(future_stack=True).to_numpy()
larga["nivel_aprobacion"] = nivel.stack(future_stack=True).to_numpy()
larga.loc[larga.origen != "dhime", "nivel_aprobacion"] = None
larga = larga[["fecha", "codigo", "nombre", "p_mm", "origen", "nivel_aprobacion"]].sort_values(["codigo", "fecha"])
larga = larga[~larga.codigo.isin(FUERA_T3)]   # D-PL3 y D-M1b: Pueblo Viejo y Encino no entran a la serie de la T3
larga.to_csv(OUT / "pl_diaria_depurada.csv", index=False, date_format="%Y-%m-%d")
cob.rename_axis("codigo").reset_index().to_csv(OUT / "pl_cobertura.csv", index=False)
pd.DataFrame(filas_excl).to_csv(OUT / "pl_exclusiones.csv", index=False)
cand.to_csv(OUT / "pl_candidatos_revision.csv", index=False)

print(cob.to_string())
assert malos == 0
print(f"\nMeses completos que no cierran con el total mensual de la T1: {malos}")
print(f"Candidatos a revisión: {len(cand)} ({len(filas_rachas)} días de rachas reemplazados)")

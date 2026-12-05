"""Valida la IMERG diaria por día local exportada desde GEE y la contrasta con la IMERG mensual de la T1.

Entrada
  datos/imerg/imerg_v07_dia_local_fonce_1998_2022.csv   (salida de codigo/02_imerg_dia_local_gee.js)
  datos/tarea1/imerg_mensual_fonce.csv                  (IMERG V07 mensual, T1)

Salida (resultados/imerg/)
  imerg_diaria_cuencas.csv        fecha, gauge_id, p_imerg_mm (día local UTC-5)
  imerg_diaria_vs_mensual_t1.csv  por cuenca y mes: suma de la diaria, mensual de la T1 y su razón

Controles (se detiene si falla alguno): 9131 días x 6 cuencas, sin duplicados ni vacíos, 48 imágenes de
30 min por día, lluvia >= 0. El contraste con la mensual no se fuerza: la mensual de la T1 es el producto
mensual (mes UTC) y la diaria suma las imágenes de 30 min por día local; deben parecerse, no coincidir.

Uso:  python codigo/03_imerg_diaria.py
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DIARIA = RAIZ / "datos/imerg/imerg_v07_dia_local_fonce_1998_2022.csv"
MENSUAL = RAIZ / "datos/tarea1/imerg_mensual_fonce.csv"
OUT = RAIZ / "resultados/imerg"
DIAS = pd.date_range("1998-01-01", "2022-12-31", freq="D")
CUENCAS = [24027010, 24027070, 24027030, 24027050, 24027040, 24027060]

d = pd.read_csv(DIARIA)
d["fecha"] = pd.to_datetime(d.fecha)
assert set(d.gauge_id) == set(CUENCAS), sorted(d.gauge_id.unique())
assert len(d) == len(DIAS) * len(CUENCAS), len(d)
assert not d.duplicated(["fecha", "gauge_id"]).any()
assert set(d.fecha) == set(DIAS)
assert d.p_imerg_mm.notna().all() and (d.p_imerg_mm >= 0).all()
assert (d.n_imagenes == 48).all(), d.loc[d.n_imagenes != 48, ["fecha", "n_imagenes"]].drop_duplicates().head()

m = pd.read_csv(MENSUAL).rename(columns={"id_estacion": "gauge_id", "p_imerg_mm": "mensual_t1_mm"})
s = (d.assign(periodo=d.fecha.dt.strftime("%Y-%m")).groupby(["gauge_id", "periodo"]).p_imerg_mm.sum()
     .rename("suma_diaria_mm").reset_index())
c = s.merge(m, on=["gauge_id", "periodo"], how="outer")
assert c.notna().all().all()
c["razon"] = (c.suma_diaria_mm / c.mensual_t1_mm).round(3)

OUT.mkdir(parents=True, exist_ok=True)
d[["fecha", "gauge_id", "p_imerg_mm"]].sort_values(["gauge_id", "fecha"]).to_csv(
    OUT / "imerg_diaria_cuencas.csv", index=False, date_format="%Y-%m-%d", float_format="%.3f")
c.to_csv(OUT / "imerg_diaria_vs_mensual_t1.csv", index=False)

res = c.groupby("gauge_id").apply(lambda g: pd.Series({
    "anual_diaria_mm": round(g.suma_diaria_mm.sum() / 25), "anual_mensual_t1_mm": round(g.mensual_t1_mm.sum() / 25),
    "razon_total": round(g.suma_diaria_mm.sum() / g.mensual_t1_mm.sum(), 3),
    "r_mensual": round(g.suma_diaria_mm.corr(g.mensual_t1_mm), 3)}), include_groups=False)
print(res.to_string())

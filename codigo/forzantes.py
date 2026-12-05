"""Forzantes diarios de la cuenca del Fonce en San Gil (24027010), en mm/dia y dia local (UTC-5).

  area_cuenca_km2()   area geodesica (elipsoide WGS84) del poligono de la cuenca
  etp_cuenca()        ETo Penman-Monteith (FAO-56) de la T2: promedio de los 6 puntos ponderado por su area de Voronoi
  q_obs_mm()          caudal observado q = 86.4 * Q / A; los dias que CAMELS-COL no trae quedan NaN (no 0)
  p_cuenca(fuente)    lluvia de cuenca; fuente = "promedio" (P = (IMERG + PL)/2, D3), "imerg", "pl" o "chirps"

Todos devuelven una pd.Series indexada por fecha. El modelo solo recibe P y ETp; Q observado nunca entra al simulador.
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd
from pyproj import Geod

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "datos"
GAUGE = 24027010
_GEOD = Geod(ellps="WGS84")


def _area_km2(geom):
    return abs(_GEOD.geometry_area_perimeter(geom)[0]) / 1e6


def poligono_cuenca():
    c = gpd.read_file(DATOS / "tarea1/shp/cuencas_fonce.shp")
    return c.loc[c.gauge_id.astype(int) == GAUGE].geometry.iloc[0]


def area_cuenca_km2():
    """Area del poligono, calculada aqui (no leida de una tabla)."""
    return _area_km2(poligono_cuenca())


def pesos_voronoi():
    """Peso de cada punto ERA5-Land = area de su region de Voronoi dentro de la cuenca / area de la cuenca."""
    v = gpd.read_file(DATOS / "tarea2/regiones_voronoi_puntos.geojson")
    a = pd.Series([_area_km2(g) for g in v.geometry], index=v.punto.astype(int))
    return a / area_cuenca_km2()


def etp_cuenca():
    eto = pd.read_csv(DATOS / "tarea2/eto_diaria_puntos.csv", parse_dates=["fecha"])
    tabla = eto.pivot(index="fecha", columns="punto", values="eto_mm")
    w = pesos_voronoi()
    if abs(w.sum() - 1) > 1e-3:
        raise ValueError(f"los pesos de Voronoi suman {w.sum():.4f}, no 1")
    return (tabla[w.index] * w).sum(axis=1, min_count=len(w)).rename("ETp")


def q_obs_mm():
    d = pd.read_csv(DATOS / "camels_col/Hydromet_data_24027010.txt", sep="\t")
    d.index = pd.to_datetime(d.Fecha, format="%d/%m/%Y")
    Q = d.Caudal.asfreq("D")                     # los dias que faltan aparecen como NaN
    return (86.4 * Q / area_cuenca_km2()).rename("q_obs")


def p_chirps():
    d = pd.read_csv(DATOS / "camels_col/Hydromet_data_24027010.txt", sep="\t")
    d.index = pd.to_datetime(d.Fecha, format="%d/%m/%Y")
    return d.Precipitacion.asfreq("D").rename("P_chirps")


def p_imerg():
    ruta = RAIZ / "resultados/imerg/imerg_diaria_cuencas.csv"
    d = pd.read_csv(ruta, parse_dates=["fecha"])
    return d.loc[d.gauge_id.astype(int) == GAUGE].set_index("fecha").p_imerg_mm.rename("P_imerg")


def p_pluviometros():
    raise NotImplementedError("lluvia areal de pluviometros: falta que Juan decida el metodo (D-M1a)")


def p_cuenca(fuente="promedio"):
    if fuente == "imerg":
        return p_imerg()
    if fuente == "pl":
        return p_pluviometros()
    if fuente == "chirps":
        return p_chirps()
    if fuente == "promedio":
        return ((p_imerg() + p_pluviometros()) / 2).rename("P")
    raise ValueError(f"fuente desconocida: {fuente}")

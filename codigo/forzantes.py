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
EXCLUIDAS_PL = {24020040: "Encino: registro poco confiable (69 % de dias utiles, 5249 -> 3141 mm/ano tras D-PL1); Juan 2026-12-05"}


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


def pesos_thiessen(codigos):
    """Pesos de Thiessen de un conjunto de estaciones: area de cada poligono de Voronoi dentro de la cuenca / area."""
    from shapely import MultiPoint, Point
    from shapely.ops import voronoi_diagram
    cat = pd.read_csv(DATOS / "ideam/pluviometros/catalogo_pl_t3.csv").set_index("codigo")
    cuenca = poligono_cuenca()
    puntos = [Point(cat.at[c, "longitud"], cat.at[c, "latitud"]) for c in codigos]
    if len(puntos) == 1:
        return pd.Series(1.0, index=list(codigos))
    celdas = voronoi_diagram(MultiPoint(puntos), envelope=cuenca.buffer(1)).geoms
    areas = [_area_km2(next(cel for cel in celdas if cel.contains(p)).intersection(cuenca)) for p in puntos]
    w = pd.Series(areas, index=list(codigos)) / area_cuenca_km2()
    if abs(w.sum() - 1) > 1e-6:
        raise ValueError(f"los pesos de Thiessen suman {w.sum():.6f}")
    return w


def p_pluviometros(devolver_pesos=False):
    """Thiessen recalculado cada dia con las estaciones que tienen dato ese dia (D-M1a, Juan 2026-12-05).
    Sin las estaciones de EXCLUIDAS_PL (D-M1b). Mamonal (fuera de la cuenca, 3.2 km) se usa, como en la T1."""
    cat = pd.read_csv(DATOS / "ideam/pluviometros/catalogo_pl_t3.csv")
    usadas = [c for c in cat.loc[cat.usada_t3, "codigo"] if c not in EXCLUIDAS_PL]
    pl = pd.read_csv(RAIZ / "resultados/pluviometros/pl_diaria_depurada.csv", parse_dates=["fecha"])
    tabla = pl.pivot(index="fecha", columns="codigo", values="p_mm")[usadas]
    hay = tabla.notna()
    P = pd.Series(float("nan"), index=tabla.index, name="P_pl")
    pesos = {}
    for combo, dias in hay.groupby(list(hay.columns)).groups.items():
        cods = [c for c, h in zip(hay.columns, combo) if h]
        if not cods:
            continue
        w = pesos_thiessen(cods)
        pesos[tuple(cods)] = (w, len(dias))
        P.loc[dias] = (tabla.loc[dias, cods] * w).sum(axis=1)
    return (P, pesos) if devolver_pesos else P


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

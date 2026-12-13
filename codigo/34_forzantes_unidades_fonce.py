"""Calcula las forzantes diarias P_i(t) y ETp_i(t) para las 6 unidades espaciales disjuntas del rio Fonce.

Entradas (sin usar caudales observados)
  datos/tarea1/shp/unidades_fonce.geojson         6 unidades espaciales disjuntas (2 098.85 km2)
  datos/tarea1/areas_cuencas.csv                  areas de las subcuencas anidadas de T1
  datos/tarea2/regiones_voronoi_puntos.geojson    6 poligonos de Voronoi de ERA5-Land
  datos/tarea2/eto_diaria_puntos.csv              ETo diaria (FAO-56) de los 6 puntos, 1998-2022
  resultados/imerg/imerg_diaria_cuencas.csv       IMERG V07 diaria por subcuenca anidada, 1998-2022
  resultados/pluviometros/pl_diaria_depurada.csv  pluviometria diaria depurada (7 estaciones, D-PL1..D-PL3)
  datos/ideam/pluviometros/catalogo_pl_t3.csv     coordenadas de los pluviometros

Salidas (resultados/forzantes_unidades/)
  forzantes_diarias_unidades.csv          fecha, unidad_id, p_imerg_mm, p_pl_mm, p_mm, etp_mm
  forzantes_diarias_cuenca_24027010.csv   forzante agregada de cuenca completa (P=(IMERG+PL)/2, D3)
  pesos_eto_unidades_voronoi.csv          matriz de pesos de area unidad x Voronoi ERA5-Land
  resumen_anual_forzantes_unidades.csv    medias anuales (mm/ano) por unidad y cuenca completa

Uso, desde la carpeta de la entrega:
  python codigo/34_forzantes_unidades_fonce.py
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.spatial import Voronoi
from shapely.geometry import Polygon

RAIZ = Path(__file__).resolve().parent.parent
GEOJSON_UNIDADES = RAIZ / "datos/tarea1/shp/unidades_fonce.geojson"
CSV_AREAS = RAIZ / "datos/tarea1/areas_cuencas.csv"
GEOJSON_VORONOI = RAIZ / "datos/tarea2/regiones_voronoi_puntos.geojson"
CSV_ETO = RAIZ / "datos/tarea2/eto_diaria_puntos.csv"
CSV_IMERG = RAIZ / "resultados/imerg/imerg_diaria_cuencas.csv"
CSV_PL = RAIZ / "resultados/pluviometros/pl_diaria_depurada.csv"
CSV_CATALOGO_PL = RAIZ / "datos/ideam/pluviometros/catalogo_pl_t3.csv"
DIR_OUT = RAIZ / "resultados/forzantes_unidades"

DIAS = pd.date_range("1998-01-01", "2022-12-31", freq="D")


def calcular_pesos_eto(unidades_3116, voronoi_3116):
    """Calcula la matriz de pesos por interseccion de area entre unidades disjuntas y Voronoi ERA5-Land."""
    filas = []
    matriz = np.zeros((len(unidades_3116), len(voronoi_3116)), dtype=float)
    for i, u in unidades_3116.iterrows():
        area_u = u.geometry.area
        for j, v in voronoi_3116.iterrows():
            area_int = u.geometry.intersection(v.geometry).area
            w = area_int / area_u
            matriz[i, j] = w
            filas.append({
                "unidad_id": u["unidad_id"],
                "punto_voronoi": int(v["punto"]),
                "area_inter_km2": round(area_int / 1e6, 4),
                "peso_en_unidad": round(w, 8),
            })
    assert np.allclose(matriz.sum(axis=1), 1.0, atol=1e-5), "Los pesos ETo por unidad no suman 1"
    return matriz, pd.DataFrame(filas)


def poligonos_thiessen(puntos_xy, caja_limite):
    """Construye poligonos de Thiessen finitos recortados a caja_limite usando 4 puntos lejanos auxiliares."""
    minx, miny, maxx, maxy = caja_limite
    dx = maxx - minx
    dy = maxy - miny
    cx, cy = (minx + maxx) / 2.0, (miny + maxy) / 2.0
    radio = 10.0 * max(dx, dy)
    extras = np.array([
        [cx - radio, cy - radio],
        [cx + radio, cy - radio],
        [cx + radio, cy + radio],
        [cx - radio, cy + radio],
    ])
    todos = np.vstack([puntos_xy, extras])
    vor = Voronoi(todos)
    marco = Polygon([(minx - dx, miny - dy), (maxx + dx, miny - dy),
                     (maxx + dx, maxy + dy), (minx - dx, maxy + dy)])

    poligonos = []
    for idx in range(len(puntos_xy)):
        reg_idx = vor.point_region[idx]
        verts = vor.regions[reg_idx]
        poly = Polygon([vor.vertices[v] for v in verts]).intersection(marco)
        poligonos.append(poly)
    return poligonos


def calcular_pl_unidades(unidades_3116):
    """Calcula P_PL diaria por unidad usando Thiessen dinamico sobre las estaciones activas de cada dia."""
    cat = pd.read_csv(CSV_CATALOGO_PL)
    # D-M1b (Juan 2026-12-05): Encino (24020040) queda fuera de la T3 por completo, igual que Pueblo Viejo.
    cat = cat[(cat["usada_t3"] == True) & (cat["codigo"] != 24020040)].copy()
    gdf_est = gpd.GeoDataFrame(
        cat,
        geometry=gpd.points_from_xy(cat["longitud"], cat["latitud"]),
        crs="EPSG:4326",
    ).to_crs("EPSG:3116").set_index("codigo")

    pl = pd.read_csv(CSV_PL)
    pl["fecha"] = pd.to_datetime(pl["fecha"])
    tabla_pl = pl.pivot(index="fecha", columns="codigo", values="p_mm").reindex(DIAS)
    codigos = list(gdf_est.index)
    tabla_pl = tabla_pl[codigos]

    caja = unidades_3116.total_bounds
    geoms_u = list(unidades_3116.geometry)
    areas_u = np.array([g.area for g in geoms_u])

    # Agrupar dias por mascara de estaciones disponibles para calcular Thiessen una sola vez por patron.
    disponible = tabla_pl.notna().values
    n_dias = len(DIAS)
    n_u = len(geoms_u)
    p_pl_u = np.zeros((n_dias, n_u), dtype=float)
    cache_pesos = {}

    valores_pl = tabla_pl.fillna(0.0).values
    for idx_dia in range(n_dias):
        mascara = tuple(bool(x) for x in disponible[idx_dia])
        if mascara not in cache_pesos:
            activos = [k for k, ok in enumerate(mascara) if ok]
            assert len(activos) >= 1, f"Dia sin estaciones activas: {DIAS[idx_dia]}"
            w_mat = np.zeros((n_u, len(codigos)), dtype=float)
            if len(activos) == 1:
                w_mat[:, activos[0]] = 1.0
            else:
                pts = np.array([[gdf_est.geometry.iloc[k].x, gdf_est.geometry.iloc[k].y] for k in activos])
                polis = poligonos_thiessen(pts, caja)
                for iu, gu in enumerate(geoms_u):
                    for pos, k_est in enumerate(activos):
                        w_mat[iu, k_est] = gu.intersection(polis[pos]).area / areas_u[iu]
                assert np.allclose(w_mat.sum(axis=1), 1.0, atol=1e-5)
            cache_pesos[mascara] = w_mat

        p_pl_u[idx_dia] = cache_pesos[mascara] @ valores_pl[idx_dia]

    print(f"Thiessen dinamico PL: {len(cache_pesos)} patrones de estaciones en {n_dias} dias.")
    return p_pl_u


def calcular_imerg_unidades(unidades_3116):
    """Calcula IMERG diaria para las 6 unidades disjuntas conservando exactamente el total de 24027010."""
    im = pd.read_csv(CSV_IMERG)
    im["fecha"] = pd.to_datetime(im["fecha"])
    piv = im.pivot(index="fecha", columns="gauge_id", values="p_imerg_mm").reindex(DIAS)
    areas_t1 = pd.read_csv(CSV_AREAS).set_index("gauge_id")["area_km2"]

    pesos_u = unidades_3116.set_index("unidad_id")["peso"]
    # Subcuencas de cabecera toman su serie directa de GEE; intercuencas por resta de masa.
    a70_int = float(areas_t1[24027070] - areas_t1[24027030] - areas_t1[24027050])
    a10_int = float(areas_t1[24027010] - areas_t1[24027070] - areas_t1[24027040] - areas_t1[24027060])

    p_70_int = (areas_t1[24027070] * piv[24027070] - areas_t1[24027030] * piv[24027030] - areas_t1[24027050] * piv[24027050]) / a70_int
    p_10_int = (areas_t1[24027010] * piv[24027010] - areas_t1[24027070] * piv[24027070] - areas_t1[24027040] * piv[24027040] - areas_t1[24027060] * piv[24027060]) / a10_int

    mat = np.column_stack([
        piv[24027030].values,
        piv[24027050].values,
        p_70_int.values,
        piv[24027040].values,
        piv[24027060].values,
        p_10_int.values,
    ])
    w = np.array([pesos_u["24027030"], pesos_u["24027050"], pesos_u["24027070_int"],
                  pesos_u["24027040"], pesos_u["24027060"], pesos_u["24027010_int"]])
    p_total_24027010 = piv[24027010].values

    # En los dias donde el micro-desajuste geometrico (1.89 km2) produce un residuo negativo minimo
    # en las intercuencas (min -0.26 mm/d), se fija en 0 y se reescala el dia para conservar
    # exactamente la masa total de la cuenca 24027010.
    dias_ajustados = 0
    for t in range(len(DIAS)):
        if (mat[t] < 0).any():
            dias_ajustados += 1
            mat[t] = np.maximum(mat[t], 0.0)
        suma_ponderada = float(mat[t] @ w)
        if suma_ponderada > 0:
            mat[t] = mat[t] * (p_total_24027010[t] / suma_ponderada)
        else:
            mat[t] = p_total_24027010[t]

    print(f"IMERG intercuencas: ajuste geometrico conservativo en {dias_ajustados}/{len(DIAS)} dias.")
    return mat, p_total_24027010


def main():
    DIR_OUT.mkdir(parents=True, exist_ok=True)
    unidades = gpd.read_file(GEOJSON_UNIDADES).to_crs("EPSG:3116")
    voronoi = gpd.read_file(GEOJSON_VORONOI).to_crs("EPSG:3116").sort_values("punto").reset_index(drop=True)
    pesos_u = unidades["peso"].values

    # 1. ETo por unidad (interseccion con Voronoi ERA5-Land)
    w_eto, df_pesos_eto = calcular_pesos_eto(unidades, voronoi)
    df_pesos_eto.to_csv(DIR_OUT / "pesos_eto_unidades_voronoi.csv", index=False)

    eto = pd.read_csv(CSV_ETO)
    eto["fecha"] = pd.to_datetime(eto["fecha"])
    piv_eto = eto.pivot(index="fecha", columns="punto", values="eto_mm").reindex(DIAS)[[1, 2, 3, 4, 5, 6]]
    eto_u = piv_eto.values @ w_eto.T
    eto_cuenca_t2 = piv_eto.values @ voronoi["peso"].values
    assert np.allclose(eto_u @ pesos_u, eto_cuenca_t2, atol=1e-4), "ETo agregada no coincide con 24027010"

    # 2. Pluviometros e IMERG por unidad
    p_pl_u = calcular_pl_unidades(unidades)
    p_pl_cuenca = p_pl_u @ pesos_u

    p_im_u, p_im_cuenca = calcular_imerg_unidades(unidades)
    assert np.allclose(p_im_u @ pesos_u, p_im_cuenca, atol=1e-5), "IMERG agregada no coincide con 24027010"

    # 3. Precipitacion combinada (D3: P = (IMERG + PL) / 2)
    p_comb_u = 0.5 * (p_im_u + p_pl_u)
    p_comb_cuenca = 0.5 * (p_im_cuenca + p_pl_cuenca)
    assert np.allclose(p_comb_u @ pesos_u, p_comb_cuenca, atol=1e-5), "P combinada no coincide con 24027010"
    assert (p_comb_u >= 0).all() and (eto_u >= 0).all()

    import forzantes as forz_ref
    p_ref = forz_ref.p_cuenca("promedio").reindex(DIAS).values
    etp_ref = forz_ref.etp_cuenca().reindex(DIAS).values
    assert np.allclose(p_comb_cuenca, p_ref, atol=0.02), "P agregada difiere de forzantes.py"
    assert np.allclose(eto_cuenca_t2, etp_ref, atol=1e-3), "ETp agregada difiere de forzantes.py"

    # Guardar series por unidad y cuenca completa
    partes = []
    for iu, uid in enumerate(unidades["unidad_id"]):
        partes.append(pd.DataFrame({
            "fecha": DIAS.strftime("%Y-%m-%d"),
            "unidad_id": uid,
            "p_imerg_mm": np.round(p_im_u[:, iu], 4),
            "p_pl_mm": np.round(p_pl_u[:, iu], 4),
            "p_mm": np.round(p_comb_u[:, iu], 4),
            "etp_mm": np.round(eto_u[:, iu], 4),
        }))
    df_unidades_out = pd.concat(partes, ignore_index=True)
    df_unidades_out.to_csv(DIR_OUT / "forzantes_diarias_unidades.csv", index=False)

    df_cuenca_out = pd.DataFrame({
        "fecha": DIAS.strftime("%Y-%m-%d"),
        "p_imerg_mm": np.round(p_im_cuenca, 4),
        "p_pl_mm": np.round(p_pl_cuenca, 4),
        "p_mm": np.round(p_comb_cuenca, 4),
        "etp_mm": np.round(eto_cuenca_t2, 4),
    })
    df_cuenca_out.to_csv(DIR_OUT / "forzantes_diarias_cuenca_24027010.csv", index=False)

    # Resumen anual medio (25 anos, 1998-2022)
    n_anos = 25.0
    resumen = (
        df_unidades_out.groupby("unidad_id", sort=False)[["p_imerg_mm", "p_pl_mm", "p_mm", "etp_mm"]]
        .sum()
        .div(n_anos)
        .round(1)
        .reset_index()
    )
    fila_c = pd.DataFrame([{
        "unidad_id": "24027010_total",
        "p_imerg_mm": round(float(df_cuenca_out["p_imerg_mm"].sum() / n_anos), 1),
        "p_pl_mm": round(float(df_cuenca_out["p_pl_mm"].sum() / n_anos), 1),
        "p_mm": round(float(df_cuenca_out["p_mm"].sum() / n_anos), 1),
        "etp_mm": round(float(df_cuenca_out["etp_mm"].sum() / n_anos), 1),
    }])
    resumen = pd.concat([resumen, fila_c], ignore_index=True)
    resumen.to_csv(DIR_OUT / "resumen_anual_forzantes_unidades.csv", index=False)

    print("\n=== RESUMEN ANUAL MEDIO DE FORZANTES (mm/ano, 1998-2022) ===")
    print(resumen.to_string(index=False))


if __name__ == "__main__":
    main()

"""Construye las 6 unidades espaciales disjuntas del Fonce y calcula propiedades de suelo y AWC desde SoilGrids v2.0.

Entradas
  datos/tarea1/shp/cuencas_fonce.shp               subcuencas anidadas de la T1
  datos/tarea1/areas_cuencas.csv                   area oficial de la cuenca (2 098.85 km2 en San Gil)
  datos/tarea2/regiones_voronoi_puntos.geojson     unidades Voronoi de la T2 (solo comparacion)
  datos/camels_col/07_CAMELS_COL_Soil_characteristics.csv  ordenes de suelo CAMELS-COL
  datos/soilgrids/{var}_{prof}_mean.tif            42 rasters SoilGrids v2.0 recortados a 24027010

Salidas
  datos/tarea1/shp/unidades_fonce.geojson          6 subcuencas/intercuencas disjuntas (suma = 2 098.85 km2)
  datos/tarea1/shp/unidades_fonce.geojson.meta.json
  resultados/suelos/suelos_unidades_fonce.csv      resumen por unidad (0-200 cm, 0-100 cm, 0-60 cm)
  resultados/suelos/suelos_capas_unidades_fonce.csv  detalle capa por capa de cada unidad
  resultados/suelos/suelos_voronoi_comparacion.csv resumen sobre regiones Voronoi (comparacion)
  resultados/suelos/comparacion_camels_col.csv     contraste SoilGrids vs ordenes de suelo CAMELS-COL
  resultados/suelos/ejemplo_calculo_awc_24027040.md  calculo paso a paso a mano para Mogoticos (24027040)

Uso, desde la carpeta de la entrega:
  python codigo/29_suelos_awc_unidades.py
"""
import hashlib
import json
from datetime import date
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from rasterio.mask import mask
from shapely.geometry import MultiPolygon, Polygon

RAIZ = Path(__file__).resolve().parent.parent
SHP_CUENCAS = RAIZ / "datos/tarea1/shp/cuencas_fonce.shp"
CSV_AREAS = RAIZ / "datos/tarea1/areas_cuencas.csv"
GEOJSON_UNIDADES = RAIZ / "datos/tarea1/shp/unidades_fonce.geojson"
GEOJSON_VORONOI = RAIZ / "datos/tarea2/regiones_voronoi_puntos.geojson"
CSV_CAMELS_SUELOS = RAIZ / "datos/camels_col/07_CAMELS_COL_Soil_characteristics.csv"
DIR_SOILGRIDS = RAIZ / "datos/soilgrids"
DIR_OUT = RAIZ / "resultados/suelos"

NODATA_RECORTE = -32768
CUENCA_SALIDA_ID = 24027010

# Capas estandar de SoilGrids v2.0 hasta 200 cm y su espesor en mm.
CAPAS = [
    ("0-5cm", 50.0),
    ("5-15cm", 100.0),
    ("15-30cm", 150.0),
    ("30-60cm", 300.0),
    ("60-100cm", 400.0),
    ("100-200cm", 1000.0),
]

# Factores de conversion verificados contra ISRIC SoilGrids v2.0 (dividir crudo entre factor).
FACTORES = {
    "sand": 10.0,     # g/kg -> % (g/100g)
    "silt": 10.0,     # g/kg -> % (g/100g)
    "clay": 10.0,     # g/kg -> % (g/100g)
    "bdod": 100.0,    # cg/cm3 -> g/cm3 (kg/dm3)
    "soc": 10.0,      # dg/kg -> g/kg
    "wv0033": 1000.0, # 10^-3 cm3/cm3 -> cm3/cm3 (fraccion volumetrica)
    "wv1500": 1000.0, # 10^-3 cm3/cm3 -> cm3/cm3 (fraccion volumetrica)
}


def sha256_archivo(ruta):
    """Calcula el hash SHA-256 en bloques de 1 MiB."""
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def limpiar_poligonos(geom):
    """Conserva solo poligonos validos eliminando lineas/puntos residuales de diferencias."""
    if geom.is_empty:
        return geom
    if isinstance(geom, (Polygon, MultiPolygon)):
        return geom.buffer(0)
    partes = [g for g in getattr(geom, "geoms", []) if isinstance(g, (Polygon, MultiPolygon)) and g.area > 0]
    if not partes:
        return Polygon()
    if len(partes) == 1:
        return partes[0].buffer(0)
    return MultiPolygon([p for part in partes for p in (part.geoms if isinstance(part, MultiPolygon) else [part])]).buffer(0)


def construir_unidades_disjuntas():
    """Genera las 6 subcuencas/intercuencas no superpuestas por diferencia topologica dentro de 24027010."""
    areas_t1 = pd.read_csv(CSV_AREAS).set_index("gauge_id")
    area_oficial_km2 = float(areas_t1.loc[CUENCA_SALIDA_ID, "area_km2"])

    cuencas = gpd.read_file(SHP_CUENCAS).to_crs("EPSG:3116")
    cuencas["geometry"] = cuencas.geometry.buffer(0)
    geom_por_id = cuencas.set_index("gauge_id")["geometry"]

    # Se recorta todo al poligono de salida (24027010) y se asigna cada zona en orden estricto
    # para resolver los micro-traslapes de frontera (0.03 km2 Taquiza-Monchia y 0.25 km2 Mogoticos-Monchia).
    b_total = geom_por_id[CUENCA_SALIDA_ID]
    u_pienta = limpiar_poligonos(geom_por_id[24027030].intersection(b_total))
    u_taquiza = limpiar_poligonos(geom_por_id[24027050].intersection(b_total).difference(u_pienta))
    ocupado = u_pienta.union(u_taquiza)

    u_merida_int = limpiar_poligonos(geom_por_id[24027070].intersection(b_total).difference(ocupado))
    ocupado = ocupado.union(u_merida_int)

    u_mogoticos = limpiar_poligonos(geom_por_id[24027040].intersection(b_total).difference(ocupado))
    ocupado = ocupado.union(u_mogoticos)

    u_monchia = limpiar_poligonos(geom_por_id[24027060].intersection(b_total).difference(ocupado))
    ocupado = ocupado.union(u_monchia)

    u_sangil_int = limpiar_poligonos(b_total.difference(ocupado))

    definicion = [
        ("24027030", "Nemizaque (Pienta)", "subcuenca", u_pienta),
        ("24027050", "Puente Llano (Taquiza)", "subcuenca", u_taquiza),
        ("24027070_int", "Merida intermedio (Fonce)", "intercuenca", u_merida_int),
        ("24027040", "Puente Cabra (Mogoticos)", "subcuenca", u_mogoticos),
        ("24027060", "Puente Arco (Monchia)", "subcuenca", u_monchia),
        ("24027010_int", "San Gil intermedio (Fonce)", "intercuenca", u_sangil_int),
    ]

    area_total_3116_km2 = sum(g.area / 1e6 for _, _, _, g in definicion)
    assert abs(area_total_3116_km2 - b_total.area / 1e6) < 1e-4, "La union no reproduce 24027010"

    # Verificacion explicita de disyuncion par a par (traslape = 0).
    for i in range(len(definicion)):
        for j in range(i + 1, len(definicion)):
            solape_km2 = definicion[i][3].intersection(definicion[j][3]).area / 1e6
            assert solape_km2 < 1e-6, f"Solape residual entre {definicion[i][0]} y {definicion[j][0]}: {solape_km2}"

    filas = []
    for uid, nombre, tipo, geom in definicion:
        area_3116 = geom.area / 1e6
        peso = area_3116 / area_total_3116_km2
        filas.append({
            "unidad_id": uid,
            "nombre": nombre,
            "tipo": tipo,
            "area_3116_km2": round(area_3116, 4),
            "peso": round(peso, 8),
            "area_km2": round(peso * area_oficial_km2, 4),
            "geometry": geom,
        })

    gdf_unidades = gpd.GeoDataFrame(filas, crs="EPSG:3116").to_crs("EPSG:4326")
    # Ajuste de redondeo en el ultimo digito para que la suma de area_km2 cierre exacto en 2098.85 km2.
    diff_area = round(area_oficial_km2 - gdf_unidades["area_km2"].sum(), 4)
    gdf_unidades.loc[gdf_unidades.index[-1], "area_km2"] = round(
        gdf_unidades.loc[gdf_unidades.index[-1], "area_km2"] + diff_area, 4
    )
    assert abs(gdf_unidades["area_km2"].sum() - area_oficial_km2) < 1e-6

    GEOJSON_UNIDADES.parent.mkdir(parents=True, exist_ok=True)
    gdf_unidades.to_file(GEOJSON_UNIDADES, driver="GeoJSON")

    meta = {
        "archivo": "tarea1/shp/unidades_fonce.geojson",
        "origen": "datos/tarea1/shp/cuencas_fonce.shp (diferencia topologica dentro de 24027010)",
        "regla_topologica": (
            "Particion estrictamente disjunta en EPSG:3116 recortada a 24027010 en orden: "
            "24027030 -> 24027050 -> 24027070_int -> 24027040 -> 24027060 -> 24027010_int. "
            "Resuelve micro-traslapes de frontera (0.03 km2 y 0.25 km2) con solape final = 0 km2."
        ),
        "area_total_oficial_km2": area_oficial_km2,
        "area_total_3116_km2": round(area_total_3116_km2, 4),
        "crs": "EPSG:4326",
        "uso_en_t3": "Unidades espaciales no superpuestas para suelos (F3), M4a, M4b y Actividad 4",
        "fecha_creacion": date.today().isoformat(),
        "tamano_bytes": GEOJSON_UNIDADES.stat().st_size,
        "sha256": sha256_archivo(GEOJSON_UNIDADES),
        "escrito_por": "codigo/29_suelos_awc_unidades.py",
    }
    GEOJSON_UNIDADES.with_name(GEOJSON_UNIDADES.name + ".meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return gdf_unidades


def leer_mascara_unidad(ruta_tif, geometria_unidad):
    """Recorta un raster SoilGrids a la geometria de una unidad (mantiene -32768 fuera)."""
    with rasterio.open(ruta_tif) as src:
        rec, _ = mask(src, [geometria_unidad], crop=True, nodata=NODATA_RECORTE, filled=True)
    return rec[0]


def resumir_suelos_por_unidades(gdf_unidades, col_id, col_nombre, col_area, col_peso):
    """Extrae promedios por capa (excluyendo pixeles 0 de SoilGrids) y totales ponderados por profundidad."""
    variables = list(FACTORES.keys())
    filas_capas = []
    filas_resumen = []

    for _, fila in gdf_unidades.iterrows():
        uid = str(fila[col_id])
        nombre = str(fila[col_nombre])
        area_km2 = float(fila[col_area])
        peso = float(fila[col_peso])
        geom = fila.geometry

        # Acumuladores ponderados por espesor de capa (mm).
        acum_200 = {v: 0.0 for v in variables}
        awc_200_mm = 0.0
        awc_100_mm = 0.0
        awc_60_mm = 0.0
        coberturas = []

        for prof, espesor_mm in CAPAS:
            arreglos = {}
            for var in variables:
                ruta = DIR_SOILGRIDS / f"{var}_{prof}_mean.tif"
                arreglos[var] = leer_mascara_unidad(ruta, geom)

            dentro = arreglos["bdod"] != NODATA_RECORTE
            n_dentro = int(dentro.sum())

            # Regla explicita: excluir pixeles con valor 0 (mascara urbana/cuerpos de agua de SoilGrids).
            valido = (
                dentro
                & (arreglos["bdod"] > 0)
                & ((arreglos["sand"] + arreglos["silt"] + arreglos["clay"]) > 0)
                & (arreglos["wv0033"] > 0)
                & (arreglos["wv1500"] > 0)
            )
            n_valido = int(valido.sum())
            n_ceros = n_dentro - n_valido
            cobertura_pct = 100.0 * n_valido / n_dentro if n_dentro > 0 else 0.0
            coberturas.append(cobertura_pct)

            medias = {}
            for var in variables:
                medias[var] = float(arreglos[var][valido].mean()) / FACTORES[var]
                acum_200[var] += medias[var] * espesor_mm

            awc_vol = medias["wv0033"] - medias["wv1500"]
            awc_capa_mm = awc_vol * espesor_mm
            awc_200_mm += awc_capa_mm
            if prof in ("0-5cm", "5-15cm", "15-30cm", "30-60cm", "60-100cm"):
                awc_100_mm += awc_capa_mm
            if prof in ("0-5cm", "5-15cm", "15-30cm", "30-60cm"):
                awc_60_mm += awc_capa_mm

            filas_capas.append({
                "unidad_id": uid,
                "nombre": nombre,
                "profundidad_cm": prof,
                "espesor_mm": espesor_mm,
                "pixeles_dentro": n_dentro,
                "pixeles_cero_excluidos": n_ceros,
                "pixeles_validos": n_valido,
                "cobertura_valida_pct": round(cobertura_pct, 3),
                "sand_pct": round(medias["sand"], 3),
                "silt_pct": round(medias["silt"], 3),
                "clay_pct": round(medias["clay"], 3),
                "bdod_g_cm3": round(medias["bdod"], 4),
                "soc_g_kg": round(medias["soc"], 3),
                "theta_fc_cm3_cm3": round(medias["wv0033"], 5),
                "theta_pmp_cm3_cm3": round(medias["wv1500"], 5),
                "awc_vol_cm3_cm3": round(awc_vol, 5),
                "awc_capa_mm": round(awc_capa_mm, 3),
            })

        espesor_total = sum(e for _, e in CAPAS)  # 2000.0 mm
        filas_resumen.append({
            "unidad_id": uid,
            "nombre": nombre,
            "area_km2": round(area_km2, 2),
            "peso": round(peso, 6),
            "cobertura_valida_min_pct": round(min(coberturas), 3),
            "sand_pct": round(acum_200["sand"] / espesor_total, 2),
            "silt_pct": round(acum_200["silt"] / espesor_total, 2),
            "clay_pct": round(acum_200["clay"] / espesor_total, 2),
            "bdod_g_cm3": round(acum_200["bdod"] / espesor_total, 3),
            "soc_g_kg": round(acum_200["soc"] / espesor_total, 2),
            "theta_fc_cm3_cm3": round(acum_200["wv0033"] / espesor_total, 4),
            "theta_pmp_cm3_cm3": round(acum_200["wv1500"] / espesor_total, 4),
            "awc_vol_cm3_cm3": round(awc_200_mm / espesor_total, 4),
            "awc_200cm_mm": round(awc_200_mm, 2),
            "awc_100cm_mm": round(awc_100_mm, 2),
            "awc_60cm_mm": round(awc_60_mm, 2),
        })

    df_resumen = pd.DataFrame(filas_resumen)
    df_capas = pd.DataFrame(filas_capas)

    # Fila de cuenca completa ponderada por area de cada unidad.
    cols_num = ["sand_pct", "silt_pct", "clay_pct", "bdod_g_cm3", "soc_g_kg",
                "theta_fc_cm3_cm3", "theta_pmp_cm3_cm3", "awc_vol_cm3_cm3",
                "awc_200cm_mm", "awc_100cm_mm", "awc_60cm_mm"]
    fila_total = {"unidad_id": "24027010_total", "nombre": "Cuenca Fonce (San Gil, ponderada)",
                  "area_km2": round(df_resumen["area_km2"].sum(), 2),
                  "peso": round(df_resumen["peso"].sum(), 6),
                  "cobertura_valida_min_pct": df_resumen["cobertura_valida_min_pct"].min()}
    for c in cols_num:
        val = float((df_resumen[c] * df_resumen["peso"]).sum())
        fila_total[c] = round(val, 4 if "cm3" in c else 2)
    df_resumen = pd.concat([df_resumen, pd.DataFrame([fila_total])], ignore_index=True)

    return df_resumen, df_capas


def comparar_con_camels(df_resumen, df_capas):
    """Contrasta los valores agregados de SoilGrids contra los ordenes de suelo de CAMELS-COL."""
    camels = pd.read_csv(CSV_CAMELS_SUELOS, sep=";")
    ids_fonce = [24027010, 24027030, 24027040, 24027050, 24027060, 24027070]
    camels_fonce = camels[camels["gauge_id"].isin(ids_fonce)].copy()

    # Mapeo directo para las subcuencas de cabecera y cuenca total; 24027070 es agregada en CAMELS-COL.
    mapa_sg = df_resumen.set_index("unidad_id").to_dict("index")
    filas = []
    for _, r in camels_fonce.iterrows():
        gid = int(r["gauge_id"])
        clave_sg = "24027010_total" if gid == 24027010 else str(gid)
        sg = mapa_sg.get(clave_sg)
        no_suelo_camels = round(float(r["water_bodies_perc"] + r["urban_perc"]), 2)
        filas.append({
            "gauge_id": gid,
            "inceptisols_pct": r["inceptisols_perc"],
            "andisols_pct": r["andisols_perc"],
            "entisols_pct": r["entisols_perc"],
            "mollisols_pct": r["mollisols_perc"],
            "alfisols_pct": r["alfisols_perc"],
            "roca_y_erosion_pct": round(float(r["rocky_misce_perc"] + r["eroded_misce_perc"]), 2),
            "agua_urbano_camels_pct": no_suelo_camels,
            "sg_sand_pct": sg["sand_pct"] if sg else np.nan,
            "sg_clay_pct": sg["clay_pct"] if sg else np.nan,
            "sg_bdod_g_cm3": sg["bdod_g_cm3"] if sg else np.nan,
            "sg_soc_g_kg": sg["soc_g_kg"] if sg else np.nan,
            "sg_awc_200cm_mm": sg["awc_200cm_mm"] if sg else np.nan,
            "sg_cobertura_valida_pct": sg["cobertura_valida_min_pct"] if sg else np.nan,
        })
    return pd.DataFrame(filas)


def escribir_ejemplo_paso_a_paso(df_capas, unidad_id="24027040"):
    """Escribe el detalle paso a paso a mano (capa por capa en mm) para una unidad espacial."""
    sub = df_capas[df_capas["unidad_id"] == unidad_id].copy()
    nombre = sub["nombre"].iloc[0]
    awc_200 = sub["awc_capa_mm"].sum()
    awc_100 = sub.loc[sub["profundidad_cm"] != "100-200cm", "awc_capa_mm"].sum()
    awc_60 = sub.loc[sub["profundidad_cm"].isin(["0-5cm", "5-15cm", "15-30cm", "30-60cm"]), "awc_capa_mm"].sum()

    lineas = [
        f"# Calculo paso a paso de propiedades y AWC: {nombre} ({unidad_id})",
        "",
        "Formula por capa $k$ de espesor $z_k$ (mm):",
        "$$\\theta_{CC,k} = \\frac{\\text{wv0033}_k}{1000}, \\quad \\theta_{PMP,k} = \\frac{\\text{wv1500}_k}{1000}, \\quad \\text{AWC}_k = (\\theta_{CC,k} - \\theta_{PMP,k}) \\cdot z_k$$",
        "",
        "| Capa (cm) | $z_k$ (mm) | Validos / Total | Arena (%) | Limo (%) | Arcilla (%) | $\\rho_b$ (g/cm3) | SOC (g/kg) | $\\theta_{CC}$ | $\\theta_{PMP}$ | $\\text{AWC}_{vol}$ | $\\text{AWC}_k$ (mm) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in sub.iterrows():
        lineas.append(
            f"| {r['profundidad_cm']} | {int(r['espesor_mm'])} | {int(r['pixeles_validos'])}/{int(r['pixeles_dentro'])} "
            f"| {r['sand_pct']:.2f} | {r['silt_pct']:.2f} | {r['clay_pct']:.2f} | {r['bdod_g_cm3']:.3f} "
            f"| {r['soc_g_kg']:.2f} | {r['theta_fc_cm3_cm3']:.4f} | {r['theta_pmp_cm3_cm3']:.4f} "
            f"| {r['awc_vol_cm3_cm3']:.4f} | {r['awc_capa_mm']:.2f} |"
        )
    lineas.extend([
        "",
        f"- **AWC acumulada 0-60 cm (600 mm):** {awc_60:.2f} mm",
        f"- **AWC acumulada 0-100 cm (1 000 mm):** {awc_100:.2f} mm",
        f"- **AWC acumulada 0-200 cm (2 000 mm):** {awc_200:.2f} mm",
    ])
    ruta = DIR_OUT / f"ejemplo_calculo_awc_{unidad_id}.md"
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return ruta


def graficar_mapa_unidades_awc(gdf_unidades, df_resumen):
    """Genera mapa espacial de las 6 unidades disjuntas (2 098.85 km2) con su AWC_200cm."""
    m = gdf_unidades.merge(df_resumen[["unidad_id", "awc_200cm_mm"]], on="unidad_id", how="left")
    m_proj = m.to_crs("EPSG:3116")
    fig, ax = plt.subplots(figsize=(7.2, 6.8), dpi=160)
    m.plot(column="awc_200cm_mm", cmap="YlGnBu", edgecolor="black", linewidth=0.9,
           legend=True, legend_kwds={"label": "AWC 0-200 cm (mm)", "shrink": 0.75}, ax=ax)

    for idx, row in m.iterrows():
        pt = m_proj.loc[idx, "geometry"].representative_point()
        pt_deg = gpd.GeoSeries([pt], crs="EPSG:3116").to_crs("EPSG:4326").iloc[0]
        ax.text(
            pt_deg.x, pt_deg.y,
            f"{row['unidad_id']}\n{row['area_km2']:.1f} km2\n{row['awc_200cm_mm']:.1f} mm",
            ha="center", va="center", fontsize=7.5, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.78, edgecolor="none"),
        )

    ax.set_xlabel("Longitud (grados)")
    ax.set_ylabel("Latitud (grados)")
    ax.set_title("Cuenca del rio Fonce (2 098.85 km2): 6 unidades disjuntas y AWC (0-200 cm)")
    fig.tight_layout()
    ruta_fig = DIR_OUT / "fig_mapa_unidades_awc.png"
    fig.savefig(ruta_fig)
    plt.close(fig)
    return ruta_fig


def main():
    DIR_OUT.mkdir(parents=True, exist_ok=True)
    gdf_unidades = construir_unidades_disjuntas()

    df_resumen, df_capas = resumir_suelos_por_unidades(
        gdf_unidades, "unidad_id", "nombre", "area_km2", "peso"
    )
    df_resumen.to_csv(DIR_OUT / "suelos_unidades_fonce.csv", index=False)
    df_capas.to_csv(DIR_OUT / "suelos_capas_unidades_fonce.csv", index=False)

    # Comparacion sobre regiones Voronoi de la T2.
    gdf_voronoi = gpd.read_file(GEOJSON_VORONOI).to_crs("EPSG:4326")
    gdf_voronoi["nombre"] = "Voronoi_P" + gdf_voronoi["punto"].astype(str)
    df_vor_resumen, _ = resumir_suelos_por_unidades(
        gdf_voronoi, "punto", "nombre", "area_km2", "peso"
    )
    df_vor_resumen.to_csv(DIR_OUT / "suelos_voronoi_comparacion.csv", index=False)

    df_camels = comparar_con_camels(df_resumen, df_capas)
    df_camels.to_csv(DIR_OUT / "comparacion_camels_col.csv", index=False)

    ruta_ej = escribir_ejemplo_paso_a_paso(df_capas, unidad_id="24027040")
    ruta_mapa = graficar_mapa_unidades_awc(gdf_unidades, df_resumen)
    print(f"Mapa espacial guardado en: {ruta_mapa.relative_to(RAIZ)}")

    print("=== RESUMEN 6 UNIDADES DISJUNTAS (0-200 cm) ===")
    print(df_resumen.to_string(index=False))
    print("\n=== COMPARACION VORONOI T2 (0-200 cm) ===")
    print(df_vor_resumen.to_string(index=False))
    print("\n=== COMPARACION CAMELS-COL ===")
    print(df_camels.to_string(index=False))
    print(f"\nEjemplo paso a paso guardado en: {ruta_ej.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()

"""Descarga los rasters de SoilGrids v2.0 via WCS, los recorta a la cuenca del rio Fonce y guarda su .meta.json.

Entrada
  datos/tarea1/shp/cuencas_fonce.shp   poligono de la cuenca completa (gauge_id 24027010, San Gil, 2 098.85 km2)

Salida (datos/soilgrids/)
  {variable}_{profundidad}_mean.tif             GeoTIFF Int16 recortado al poligono (nodata = -32768 fuera de cuenca)
  {variable}_{profundidad}_mean.tif.meta.json   origen, unidades crudas, factor de conversion, fecha y SHA-256

Variables (7) x profundidades estandar hasta 200 cm (6) = 42 capas:
  sand, silt, clay   fraccion de particulas (crudo g/kg; dividir entre 10 para obtener % o g/100g)
  bdod               densidad aparente tierra fina (crudo cg/cm3; dividir entre 100 para kg/dm3 = g/cm3)
  soc                carbono organico del suelo (crudo dg/kg; dividir entre 10 para g/kg)
  wv0033             contenido volumetrico de agua a 33 kPa / 330 cm, CC (crudo 10^-3 cm3/cm3; / 10 -> vol%, / 1000 -> cm3/cm3)
  wv1500             contenido volumetrico de agua a 1500 kPa / 15 000 cm, PMP (crudo 10^-3 cm3/cm3; / 10 -> vol%, / 1000 -> cm3/cm3)

Nota de valores cero: SoilGrids v2.0 entrega Int16 sin valor nodata en cabecera y asigna 0 en pixeles
sin prediccion de suelo (agua o zonas urbanas). Este script conserva los valores crudos dentro del poligono
(sin recortes silenciosos) y usa -32768 unicamente como mascara exterior al recorte de la cuenca.

Uso, desde la carpeta de la entrega:
  python codigo/28_descargar_soilgrids.py
"""
import hashlib
import json
import time
from datetime import date
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.io import MemoryFile
from rasterio.mask import mask
import requests

RAIZ = Path(__file__).resolve().parent.parent
SHP_CUENCAS = RAIZ / "datos/tarea1/shp/cuencas_fonce.shp"
SALIDA = RAIZ / "datos/soilgrids"
CUENCA_SALIDA_ID = 24027010
MARGEN_GRADOS = 0.01
NODATA_RECORTE = -32768
ESTADISTICO = "mean"
REINTENTOS = 3

PROFUNDIDADES = ["0-5cm", "5-15cm", "15-30cm", "30-60cm", "60-100cm", "100-200cm"]

# Metadatos verificados contra DescribeCoverage y documentacion oficial de ISRIC SoilGrids v2.0.
VARIABLES = {
    "sand": {
        "descripcion": "Proporcion de arena (> 0.05 mm) en tierra fina",
        "unidades_crudas": "g/kg",
        "factor_conversion": 10,
        "unidades_convencionales": "g/100g (%)",
    },
    "silt": {
        "descripcion": "Proporcion de limo (0.002-0.05 mm) en tierra fina",
        "unidades_crudas": "g/kg",
        "factor_conversion": 10,
        "unidades_convencionales": "g/100g (%)",
    },
    "clay": {
        "descripcion": "Proporcion de arcilla (< 0.002 mm) en tierra fina",
        "unidades_crudas": "g/kg",
        "factor_conversion": 10,
        "unidades_convencionales": "g/100g (%)",
    },
    "bdod": {
        "descripcion": "Densidad aparente de la fraccion de tierra fina",
        "unidades_crudas": "cg/cm3",
        "factor_conversion": 100,
        "unidades_convencionales": "kg/dm3 (g/cm3)",
    },
    "soc": {
        "descripcion": "Contenido de carbono organico del suelo (tierra fina)",
        "unidades_crudas": "dg/kg",
        "factor_conversion": 10,
        "unidades_convencionales": "g/kg",
    },
    "wv0033": {
        "descripcion": "Contenido volumetrico de agua a 33 kPa (~330 cm, capacidad de campo)",
        "unidades_crudas": "10^-3 cm3/cm3 (0.1 vol%)",
        "factor_conversion": 10,
        "unidades_convencionales": "10^-2 cm3/cm3 (vol%); dividir por 1000 para cm3/cm3",
    },
    "wv1500": {
        "descripcion": "Contenido volumetrico de agua a 1500 kPa (~15 000 cm, punto de marchitez)",
        "unidades_crudas": "10^-3 cm3/cm3 (0.1 vol%)",
        "factor_conversion": 10,
        "unidades_convencionales": "10^-2 cm3/cm3 (vol%); dividir por 1000 para cm3/cm3",
    },
}


def sha256_archivo(ruta):
    """Calcula el hash SHA-256 en bloques de 1 MiB."""
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def cargar_poligono_cuenca():
    """Lee el poligono completo del rio Fonce hasta San Gil en WGS84 (EPSG:4326)."""
    cuencas = gpd.read_file(SHP_CUENCAS)
    cuenca = cuencas[cuencas["gauge_id"] == CUENCA_SALIDA_ID].to_crs("EPSG:4326")
    if len(cuenca) != 1:
        raise ValueError(f"Se esperaba 1 poligono para gauge_id={CUENCA_SALIDA_ID}, se hallaron {len(cuenca)}")
    return cuenca


def descargar_wcs_recortado(sesion, variable, profundidad, cuenca_gdf, bbox_deg):
    """Consulta el WCS de ISRIC SoilGrids v2.0 y recorta el GeoTIFF al poligono de la cuenca."""
    coverage_id = f"{variable}_{profundidad}_{ESTADISTICO}"
    url_base = f"https://maps.isric.org/mapserv?map=/map/{variable}.map"
    min_lon, min_lat, max_lon, max_lat = bbox_deg
    parametros = [
        ("SERVICE", "WCS"),
        ("VERSION", "2.0.1"),
        ("REQUEST", "GetCoverage"),
        ("COVERAGEID", coverage_id),
        ("FORMAT", "image/tiff"),
        ("SUBSET", f"long({min_lon - MARGEN_GRADOS:.6f},{max_lon + MARGEN_GRADOS:.6f})"),
        ("SUBSET", f"lat({min_lat - MARGEN_GRADOS:.6f},{max_lat + MARGEN_GRADOS:.6f})"),
        ("SUBSETTINGCRS", "http://www.opengis.net/def/crs/EPSG/0/4326"),
        ("OUTPUTCRS", "http://www.opengis.net/def/crs/EPSG/0/4326"),
    ]

    ultimo_error = None
    for intento in range(1, REINTENTOS + 1):
        try:
            respuesta = sesion.get(url_base, params=parametros, timeout=90)
            content_type = respuesta.headers.get("Content-Type", "").lower()
            if respuesta.status_code == 200 and "tiff" in content_type:
                break
            ultimo_error = RuntimeError(
                f"HTTP {respuesta.status_code} ({content_type}): {respuesta.text[:250]}"
            )
        except requests.RequestException as exc:
            ultimo_error = exc
        time.sleep(2 * intento)
    else:
        raise RuntimeError(f"Fallo descarga de {coverage_id} tras {REINTENTOS} intentos: {ultimo_error}")

    with MemoryFile(respuesta.content) as mem:
        with mem.open() as src:
            arreglo_recortado, transform_recortado = mask(
                src,
                cuenca_gdf.geometry,
                crop=True,
                nodata=NODATA_RECORTE,
                filled=True,
            )
            perfil = src.profile.copy()
            perfil.update(
                driver="GTiff",
                height=arreglo_recortado.shape[1],
                width=arreglo_recortado.shape[2],
                transform=transform_recortado,
                nodata=NODATA_RECORTE,
                compress="deflate",
            )
    return arreglo_recortado[0], perfil, respuesta.url


def escribir_metadatos(ruta_tif, variable, profundidad, perfil, datos_cuenca, url_consulta):
    """Guarda el archivo .meta.json junto al GeoTIFF con origen, unidades y SHA-256."""
    info = VARIABLES[variable]
    coverage_id = f"{variable}_{profundidad}_{ESTADISTICO}"
    valores_dentro = datos_cuenca[datos_cuenca != NODATA_RECORTE]
    valores_positivos = valores_dentro[valores_dentro > 0]
    factor = info["factor_conversion"]

    meta = {
        "archivo": f"soilgrids/{ruta_tif.name}",
        "origen": f"ISRIC SoilGrids v2.0 WCS (https://maps.isric.org/mapserv?map=/map/{variable}.map)",
        "url_consulta": url_consulta,
        "coverage_id": coverage_id,
        "variable": variable,
        "descripcion": info["descripcion"],
        "profundidad_cm": profundidad,
        "estadistico": ESTADISTICO,
        "crs": str(perfil["crs"]),
        "resolucion_grados": [abs(float(perfil["transform"].a)), abs(float(perfil["transform"].e))],
        "dimensiones_px": [int(perfil["height"]), int(perfil["width"])],
        "dtype": str(perfil["dtype"]),
        "nodata_recorte": NODATA_RECORTE,
        "pixeles_dentro_cuenca": int(valores_dentro.size),
        "pixeles_cero_sin_suelo": int((valores_dentro == 0).sum()),
        "rango_crudo_gt0": [int(valores_positivos.min()), int(valores_positivos.max())],
        "media_cruda_gt0": round(float(valores_positivos.mean()), 2),
        "unidades_crudas": info["unidades_crudas"],
        "factor_conversion": factor,
        "unidades_convencionales": info["unidades_convencionales"],
        "media_convencional_gt0": round(float(valores_positivos.mean()) / factor, 4),
        "nota_ceros_soilgrids": (
            "SoilGrids v2.0 asigna 0 a pixeles urbanos o cuerpos de agua sin prediccion de suelo; "
            "no se aplicaron recortes silenciosos."
        ),
        "uso_en_t3": "Calculo de AWC, propiedades fisicas por capa y parametros Rosetta para F3, F7 y M4",
        "fecha_descarga": date.today().isoformat(),
        "tamano_bytes": ruta_tif.stat().st_size,
        "sha256": sha256_archivo(ruta_tif),
        "escrito_por": "codigo/28_descargar_soilgrids.py",
    }
    ruta_meta = ruta_tif.with_name(ruta_tif.name + ".meta.json")
    ruta_meta.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return meta


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    cuenca = cargar_poligono_cuenca()
    bbox = cuenca.total_bounds
    sesion = requests.Session()

    resumen = []
    total = len(VARIABLES) * len(PROFUNDIDADES)
    contador = 0
    for variable in VARIABLES:
        for profundidad in PROFUNDIDADES:
            contador += 1
            nombre = f"{variable}_{profundidad}_{ESTADISTICO}.tif"
            ruta_tif = SALIDA / nombre
            datos, perfil, url_consulta = descargar_wcs_recortado(
                sesion, variable, profundidad, cuenca, bbox
            )
            with rasterio.open(ruta_tif, "w", **perfil) as dst:
                dst.write(datos, 1)

            meta = escribir_metadatos(ruta_tif, variable, profundidad, perfil, datos, url_consulta)
            resumen.append(meta)
            print(
                f"[{contador:02d}/{total}] {nombre:30s} | px={meta['dimensiones_px']} "
                f"| ceros={meta['pixeles_cero_sin_suelo']} "
                f"| media_conv={meta['media_convencional_gt0']} ({meta['unidades_convencionales']}) "
                f"| sha256={meta['sha256'][:12]}"
            )

    print(f"\nDescarga completada: {len(resumen)} capas en {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()

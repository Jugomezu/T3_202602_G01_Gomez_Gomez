"""Copia a datos/ los insumos de las tareas 1 y 2 y escribe, junto a cada archivo, un .meta.json con su origen.

El origen es el repositorio Jugomezu/hidrologia-cuenca-fonce (T1 en Analisis_De_Cuenca/, T2 en
T2_202602_G01_Gomez_Gomez_Na/). El .meta.json guarda la ruta de origen, el commit, el tamano y el SHA-256,
para poder comprobar que la copia es identica al archivo de la tarea anterior.

Uso, desde la carpeta de la entrega:
    python codigo/00_copiar_insumos.py --origen RUTA/AL/CLON/DE/hidrologia-cuenca-fonce

Si el origen no esta disponible, datos/ ya trae las copias versionadas; este script solo documenta como se hicieron.
"""

import argparse
import hashlib
import json
import shutil
import subprocess
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
T1 = "Analisis_De_Cuenca"
T2 = "T2_202602_G01_Gomez_Gomez_Na"

# (ruta en el repositorio de origen, ruta en datos/, para que sirve en la T3)
INSUMOS = [
    (f"{T1}/data/camels_col/hydromet/3_Hydrometeorological_data/Hydromet_data_24027010.txt",
     "camels_col/Hydromet_data_24027010.txt", "Q diario San Gil (columna Caudal, m3/s); CHIRPS diaria de contraste"),
    (f"{T1}/data/camels_col/07_CAMELS_COL_Soil_characteristics.csv",
     "camels_col/07_CAMELS_COL_Soil_characteristics.csv", "ordenes de suelo (contexto)"),
    (f"{T1}/out/shp_fonce/areas_cuencas.csv", "tarea1/areas_cuencas.csv", "area de la cuenca (2 098.85 km2)"),
    *[(f"{T1}/out/shp_fonce/cuencas_fonce.{ext}", f"tarea1/shp/cuencas_fonce.{ext}", "subcuencas anidadas")
      for ext in ("shp", "shx", "dbf", "prj", "cpg")],
    *[(f"{T1}/out/shp_fonce/estaciones_fonce.{ext}", f"tarea1/shp/estaciones_fonce.{ext}", "estaciones de la T1")
      for ext in ("shp", "shx", "dbf", "prj", "cpg")],
    (f"{T1}/out/imerg_mensual_fonce.csv", "tarea1/imerg_mensual_fonce.csv", "IMERG mensual (contraste de la diaria)"),
    (f"{T1}/out/pluviometros_fonce_mensual_depurado.csv", "tarea1/pluviometros_fonce_mensual_depurado.csv",
     "PL mensual depurada (contraste de la diaria)"),
    (f"{T1}/out/pluviometros_fonce_diario.csv", "tarea1/pluviometros_fonce_diario.csv", "PL diaria 1981-2000 (3 estaciones)"),
    (f"{T1}/scripts/07_pluviometros_dhime.py", "tarea1/07_pluviometros_dhime.py", "tabla EXCLUSIONES del QC de la PL"),
    (f"{T1}/out/flujo_base_bfi.csv", "tarea1/flujo_base_bfi.csv", "BFI Lyne-Hollick (Ladson et al. 2013)"),
    (f"{T1}/out/tiempos_concentracion.csv", "tarea1/tiempos_concentracion.csv", "contraste de n*k de Nash"),
    (f"{T1}/out/geologia_sgc_fonce_unidades.csv", "tarea1/geologia_sgc_fonce_unidades.csv", "supuestos de Ks y Sy"),
    (f"{T2}/productos/punto1/eto_diaria_puntos.csv", "tarea2/eto_diaria_puntos.csv",
     "ETo Penman-Monteith (FAO-56) diaria, 6 puntos, dia local"),
    (f"{T2}/datos/punto1/era5land_puntos/regiones_voronoi_puntos.geojson", "tarea2/regiones_voronoi_puntos.geojson",
     "pesos de la ETo; candidatas a unidades de M4"),
    (f"{T2}/productos/punto1/budyko_resumen.csv", "tarea2/budyko_resumen.csv", "Budyko-Fu (omega 2.66)"),
    (f"{T2}/productos/punto1/balance_hidrico_resumen.csv", "tarea2/balance_hidrico_resumen.csv", "balance de largo plazo"),
    (f"{T2}/datos/punto1/mapbiomas/colombia_coverage_2022_fonce.tif", "mapbiomas/colombia_coverage_2022_fonce.tif",
     "coberturas 2022 (interpretacion de raices)"),
]


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--origen", required=True, help="clon local de Jugomezu/hidrologia-cuenca-fonce")
    origen = Path(parser.parse_args().origen).resolve()
    commit = subprocess.run(["git", "-C", str(origen), "rev-parse", "HEAD"], capture_output=True, text=True,
                            check=True).stdout.strip()
    for ruta_origen, ruta_destino, uso in INSUMOS:
        src, dst = origen / ruta_origen, RAIZ / "datos" / ruta_destino
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        assert sha256(src) == sha256(dst)
        meta = {"archivo": ruta_destino, "origen": f"Jugomezu/hidrologia-cuenca-fonce:{ruta_origen}",
                "commit_origen": commit, "uso_en_t3": uso, "fecha_copia": date.today().isoformat(),
                "tamano_bytes": dst.stat().st_size, "sha256": sha256(dst),
                "escrito_por": "codigo/00_copiar_insumos.py"}
        dst.with_name(dst.name + ".meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n",
                                                          encoding="utf-8")
        print(f"{ruta_destino}  {meta['sha256'][:12]}")


if __name__ == "__main__":
    main()

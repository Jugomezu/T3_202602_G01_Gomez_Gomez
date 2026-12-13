"""Mapa de la cuenca para la presentacion: poligono del Fonce hasta San Gil, regiones de Voronoi de los 6 puntos
ERA5-Land que dan la ETp (Penman-Monteith FAO-56, T2) y los pluviometros de DHIME usados y excluidos en la T3.

Solo dibuja datos que ya estan en `datos/`; no calcula ninguna cifra nueva.
Salida: figuras/mapa_cuenca.pdf y .png, y figuras/firmas_ciclo_presentacion.png (panel de ciclo mensual de la
figura de firmas del script 26, recortado para la diapositiva) y figuras/m4b_lambda_presentacion.png (panel de lambda del script 38).

Uso: python codigo/30_mapa_presentacion.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # dibuja a archivo, sin ventana
import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "figuras"

# La estacion que la T3 excluye por registro poco confiable (D-M1b), ademas de las marcadas en el catalogo (D-PL3)
CODIGOS_EXCLUIDOS_EXTRA = {24020040}


def leer_insumos():
    """Lee el poligono de la cuenca de San Gil, las regiones de Voronoi y el catalogo de pluviometros."""
    cuencas = gpd.read_file(RAIZ / "datos" / "tarea1" / "shp" / "cuencas_fonce.shp")
    cuenca_san_gil = cuencas[cuencas["gauge_id"].astype(str) == "24027010"]
    voronoi = gpd.read_file(RAIZ / "datos" / "tarea2" / "regiones_voronoi_puntos.geojson")
    catalogo = pd.read_csv(RAIZ / "datos" / "ideam" / "pluviometros" / "catalogo_pl_t3.csv")
    # Una estacion se usa si el catalogo la marca como usada y no esta en la lista de excluidas de forzantes.py
    catalogo["usada"] = catalogo["usada_t3"] & ~catalogo["codigo"].isin(CODIGOS_EXCLUIDOS_EXTRA)
    return cuenca_san_gil, voronoi, catalogo


def dibujar_mapa(cuenca_san_gil, voronoi, catalogo):
    fig, ax = plt.subplots(figsize=(6.0, 7.4))
    voronoi.plot(ax=ax, column="punto", cmap="Pastel2", edgecolor="white", linewidth=1.2, alpha=0.9)
    cuenca_san_gil.boundary.plot(ax=ax, color="#1b1f24", linewidth=1.8)
    # Punto ERA5-Land de cada region, con la altura media de su franja (z_region, de la T2)
    for _, fila in voronoi.iterrows():
        ax.plot(fila["lon"], fila["lat"], marker="s", color="#555555", markersize=7)
        ax.annotate(f"{fila['z_region']:.0f} m", (fila["lon"], fila["lat"]), xytext=(5, 4),
                    textcoords="offset points", fontsize=11, color="#222222")
    usadas = catalogo[catalogo["usada"]]
    excluidas = catalogo[~catalogo["usada"]]
    ax.scatter(usadas["longitud"], usadas["latitud"], marker="^", s=110, color="#2a7fd6", edgecolor="k",
               zorder=5, label=f"Pluviómetro DHIME usado ({len(usadas)})")
    ax.scatter(excluidas["longitud"], excluidas["latitud"], marker="x", s=110, color="#c0392b",
               zorder=5, label=f"Pluviómetro excluido ({len(excluidas)}):\nPueblo Viejo y Encino (D-PL3, D-M1b)")
    ax.plot([], [], marker="s", color="#555555", linestyle="none", label="Punto ERA5-Land (ETp) y su región de Voronoi;\ncifra = altura media de la región")
    ax.set_xlabel("Longitud", fontsize=11)
    ax.set_ylabel("Latitud", fontsize=11)
    ax.set_title("Río Fonce hasta San Gil (24027010)", fontsize=13)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), fontsize=11, frameon=False, ncol=1)
    ax.set_aspect("equal")
    fig.tight_layout()
    SALIDA.mkdir(exist_ok=True)
    fig.savefig(SALIDA / "mapa_cuenca.pdf")
    fig.savefig(SALIDA / "mapa_cuenca.png", dpi=200)
    plt.close(fig)


def recortar_ciclo_firmas():
    """Recorta el panel de arriba (ciclo mensual) de la figura de firmas del script 26, para que se lea en una diapositiva.
    No redibuja ni recalcula: es la misma imagen, cortada por la mitad."""
    from PIL import Image

    imagen = Image.open(SALIDA / "firmas_ciclo_y_maximos.png")
    ancho_px, alto_px = imagen.size
    panel_ciclo = imagen.crop((0, 0, ancho_px, int(alto_px * 0.495)))
    panel_ciclo.save(SALIDA / "firmas_ciclo_presentacion.png")


def recortar_lambda_m4b():
    """Recorta el panel izquierdo (barrido de lambda en M4b) de la figura del script 38. Misma imagen, sin redibujar."""
    from PIL import Image

    imagen = Image.open(RAIZ / "resultados" / "m4" / "fig_m4b_lambda_calibracion.png")
    ancho_px, alto_px = imagen.size
    panel_lambda = imagen.crop((0, 0, int(ancho_px * 0.495), alto_px))
    panel_lambda.save(SALIDA / "m4b_lambda_presentacion.png")


if __name__ == "__main__":
    dibujar_mapa(*leer_insumos())
    recortar_ciclo_firmas()
    recortar_lambda_m4b()
    print("figuras/mapa_cuenca.pdf")

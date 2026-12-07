"""Esquema de compartimentos de M2 (HBV simplificado, 3.2): figura del informe y del documento de trabajo.

Dibuja los tres tanques (SM, U, L), los flujos que los conectan y, junto a cada flujo, la ecuacion que lo calcula y
el parametro que lo controla. Los niveles de agua de los tanques son ilustrativos (no son resultados de ninguna
corrida): no usa datos ni corre el modelo.
Salidas: figuras/esquema_m2.pdf (informe), figuras/esquema_m2.png y figuras/esquema_m2.svg (documento de trabajo)
Uso: python codigo/16_esquema_m2.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "figuras"

# Colores distinguibles en pantalla, en papel y en escala de grises (un color por tanque y por flujo)
C_SUELO, C_RAPIDO, C_LENTO = "#a0693a", "#3b82d6", "#6b5fd1"
C_AGUA, C_ET, C_RIO, C_TEXTO = "#2a7fd6", "#e07a1f", "#b8860b", "#1b1f24"


def tanque(ax, x, y, ancho, alto, nivel, color, titulo, sub):
    """Tanque con su nivel (fraccion 0-1, ilustrativo), el nombre arriba y el parametro de tamano abajo."""
    ax.add_patch(Rectangle((x, y), ancho, alto * nivel, color=color, alpha=0.85, lw=0))
    ax.plot([x, x, x + ancho, x + ancho], [y + alto, y, y, y + alto], color="#4a5560", lw=2.2, solid_capstyle="butt")
    ax.text(x + ancho / 2, y + alto + 0.12, titulo, ha="center", va="bottom", fontsize=13, fontweight="bold", color=C_TEXTO)
    if sub:
        ax.text(x + ancho / 2, y - 0.12, sub, ha="center", va="top", fontsize=10.5, color="#4a5560")


def flecha(ax, p0, p1, color, rad=0.0):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=22, lw=2.6, color=color,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))


def etiqueta(ax, x, y, simbolo, ecuacion, color, ha="center"):
    ax.text(x, y, simbolo, ha=ha, va="bottom", fontsize=15, fontweight="bold", color=color)
    ax.text(x, y - 0.05, ecuacion, ha=ha, va="top", fontsize=10.5, color=C_TEXTO)


def dibujar():
    fig, ax = plt.subplots(figsize=(9.6, 4.95))
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 6.6)
    ax.axis("off")

    # Tanques: SM a la izquierda, U arriba a la derecha, L debajo de U (niveles ilustrativos)
    tanque(ax, 0.6, 0.8, 2.4, 2.4, 0.62, C_SUELO, "SM · suelo", "tamaño: FC")
    tanque(ax, 6.6, 3.9, 2.4, 1.4, 0.35, C_RAPIDO, "U · rápido", "")
    tanque(ax, 6.6, 0.6, 2.4, 1.4, 0.55, C_LENTO, "L · lento", "")

    # Lluvia que entra al suelo (a la izquierda del titulo del tanque)
    flecha(ax, (0.9, 6.3), (0.9, 3.3), C_AGUA)
    etiqueta(ax, 1.15, 5.2, "P", "lluvia de cuenca", C_AGUA, ha="left")
    # ET que sale del suelo
    flecha(ax, (2.7, 3.3), (3.4, 4.9), C_ET)
    etiqueta(ax, 3.6, 6.1, "E", "ET real   (parametro: LP)\nE = min[W, ETp·f]\nf = min(1, W/(LP·FC))", C_ET, ha="left")

    # Del suelo al tanque rapido: R + X (etiqueta debajo de la flecha)
    flecha(ax, (3.2, 2.4), (6.5, 4.1), C_AGUA)
    etiqueta(ax, 4.85, 2.05, "R + X", "R = P·(SM/FC)^β\nparametro: β\nX = exceso sobre FC", C_AGUA)

    # Percolacion de U a L (flecha en el borde izquierdo para no tapar los titulos)
    flecha(ax, (6.95, 3.85), (6.95, 2.55), C_AGUA)
    etiqueta(ax, 7.15, 3.4, "D", "D = min(PERC, U*)\nparametro: PERC", C_AGUA, ha="left")

    # Salidas al rio
    flecha(ax, (9.2, 4.7), (11.2, 3.6), C_RAPIDO)
    etiqueta(ax, 10.6, 5.6, "qr", "qr = k1·(U* − D)\nparametro: k1", C_RAPIDO)
    flecha(ax, (9.2, 1.4), (11.2, 2.45), C_LENTO)
    etiqueta(ax, 10.7, 1.45, "qb", "qb = k2·L*\nparametro: k2", C_LENTO)
    ax.text(11.95, 3.0, "q", ha="center", va="center", fontsize=17, fontweight="bold", color=C_RIO,
            bbox=dict(boxstyle="round,pad=0.35", fc="#fff6d8", ec=C_RIO, lw=1.6))
    ax.text(11.95, 2.55, "río", ha="center", va="top", fontsize=10.5, color=C_TEXTO)
    ax.text(11.95, 2.15, "q = qr + qb", ha="center", va="top", fontsize=10.5, color=C_TEXTO)

    ax.text(0.6, 0.12, "Un día: R, X y E salen de SM con SM(t−1); D, qr y qb de U y L. Todo en mm/día. "
            "Niveles ilustrativos.", fontsize=9.5, color="#4a5560", ha="left")
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    SALIDA.mkdir(exist_ok=True)
    fig = dibujar()
    for ext in ("pdf", "png", "svg"):
        fig.savefig(SALIDA / f"esquema_m2.{ext}", dpi=200, facecolor="white", bbox_inches="tight")
    print("->", ", ".join(f"figuras/esquema_m2.{e}" for e in ("pdf", "png", "svg")))

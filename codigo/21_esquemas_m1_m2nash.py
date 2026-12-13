"""Esquemas de compartimentos de M1 (embalse lineal, 3.1), de M2 con cascada de Nash sobre qr (3.2 y 4.1) y de
M4a/M4b (semidistribuido, 6 unidades que reutilizan el paso de M2).

Mismo estilo que el esquema de M2 (`16_esquema_m2.py`): tanques, flujos y, junto a cada flujo, la ecuacion que lo
calcula y el parametro que lo controla. Los niveles de agua son ilustrativos (no son resultados de ninguna corrida):
no usa datos ni corre el modelo.
Salidas: figuras/esquema_m1.{pdf,png,svg}, figuras/esquema_m2_nash.{pdf,png,svg} y figuras/esquema_m4.{pdf,png,svg}
Las 6 unidades y sus pesos A_i/A se leen de resultados/m4/coberturas_mapbiomas_unidades.csv (script 36).
Uso: python codigo/21_esquemas_m1_m2nash.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "figuras"

# Mismos colores que el esquema de M2 (un color por tanque y por flujo)
C_SUELO, C_RAPIDO, C_LENTO = "#a0693a", "#3b82d6", "#6b5fd1"
C_AGUA, C_ET, C_RIO, C_TEXTO = "#2a7fd6", "#e07a1f", "#b8860b", "#1b1f24"
C_NASH = "#2c9c8a"


def tanque(ax, x, y, ancho, alto, nivel, color, titulo, sub, letra=13):
    """Tanque con su nivel (fraccion 0-1, ilustrativo), el nombre arriba y el parametro de tamano abajo."""
    ax.add_patch(Rectangle((x, y), ancho, alto * nivel, color=color, alpha=0.85, lw=0))
    ax.plot([x, x, x + ancho, x + ancho], [y + alto, y, y, y + alto], color="#4a5560", lw=2.2, solid_capstyle="butt")
    if titulo:
        ax.text(x + ancho / 2, y + alto + 0.12, titulo, ha="center", va="bottom", fontsize=letra,
                fontweight="bold", color=C_TEXTO)
    if sub:
        ax.text(x + ancho / 2, y - 0.12, sub, ha="center", va="top", fontsize=10.5, color="#4a5560")


def flecha(ax, p0, p1, color, rad=0.0, lw=2.6):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=22, lw=lw, color=color,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))


def etiqueta(ax, x, y, simbolo, ecuacion, color, ha="center"):
    ax.text(x, y, simbolo, ha=ha, va="bottom", fontsize=15, fontweight="bold", color=color)
    ax.text(x, y - 0.05, ecuacion, ha=ha, va="top", fontsize=10.5, color=C_TEXTO)


def rio(ax, x, y, texto_abajo):
    ax.text(x, y, "q", ha="center", va="center", fontsize=17, fontweight="bold", color=C_RIO,
            bbox=dict(boxstyle="round,pad=0.35", fc="#fff6d8", ec=C_RIO, lw=1.6))
    ax.text(x, y - 0.45, "río", ha="center", va="top", fontsize=10.5, color=C_TEXTO)
    if texto_abajo:
        ax.text(x, y - 0.85, texto_abajo, ha="center", va="top", fontsize=10.5, color=C_TEXTO)


def pesos_ejemplo(n, k_dias, n_dias):
    """Fraccion de un pulso de qr que sale cada dia de una cascada de n tanques iguales (n entero).

    F(t) = 1 - exp(-t/k) * sum_{i<n} (t/k)^i / i!  es la fraccion que ya salio a los t dias (gamma con forma n);
    lo que sale el dia j es F(j+1) - F(j). Mismo calculo que `nash.pesos_nash`, escrito a mano para la figura.
    """
    from math import exp, factorial

    def F(t):
        return 1.0 - exp(-t / k_dias) * sum((t / k_dias) ** i / factorial(i) for i in range(n))

    return [F(j + 1) - F(j) for j in range(n_dias)]


def dibujar_m1():
    """M1: un solo tanque S. Entra P, salen E (limitada por W/Sc) y q (fraccion k de lo que queda)."""
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    ax.set_xlim(0, 11.0)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    tanque(ax, 3.2, 1.0, 2.8, 2.6, 0.55, C_SUELO, "", "S · tanque único")
    # Linea punteada del umbral Sc dentro del tanque (ilustrativa)
    ax.plot([3.2, 6.0], [1.0 + 2.6 * 0.8] * 2, ls="--", color="#4a5560", lw=1.2)
    ax.text(6.1, 1.0 + 2.6 * 0.8, "Sc: umbral de ET", va="center", fontsize=10.5, color="#4a5560")

    # Lluvia
    flecha(ax, (3.6, 5.9), (3.6, 3.75), C_AGUA)
    etiqueta(ax, 1.4, 5.3, "P", "lluvia de cuenca\nW = S(t−1) + P", C_AGUA)
    # ET real
    flecha(ax, (5.6, 3.75), (6.6, 5.4), C_ET)
    etiqueta(ax, 6.8, 5.9, "E", "ET real   (parámetro: Sc)\nE = min[W, ETp·min(1, W/Sc)]", C_ET, ha="left")
    # Descarga
    flecha(ax, (6.15, 1.8), (9.0, 1.8), C_AGUA)
    etiqueta(ax, 7.55, 1.45, "q", "q = k·(W − E)\nparámetro: k", C_AGUA)
    rio(ax, 9.7, 1.8, "")

    ax.text(0.3, 0.12, "Orden en un día: W (entra P) → E → q → S(t) = W − E − q. Todo en mm/día. "
            "Nivel ilustrativo.", fontsize=9.5, color="#4a5560", ha="left")
    fig.tight_layout()
    return fig


def dibujar_m2_nash():
    """M2 igual que en el esquema 16, con la cascada de Nash (n tanques iguales, constante k) sobre qr."""
    fig, (ax, ax_ej) = plt.subplots(2, 1, figsize=(11.6, 8.4), gridspec_kw={"height_ratios": [5.3, 2.6]})
    ax.set_xlim(0, 15.6)
    ax.set_ylim(0, 6.8)
    ax.axis("off")

    # Tanques de M2 (mismas posiciones que el esquema 16)
    tanque(ax, 0.6, 0.8, 2.4, 2.4, 0.62, C_SUELO, "SM · suelo", "tamaño: FC")
    tanque(ax, 6.6, 3.9, 2.4, 1.4, 0.35, C_RAPIDO, "U · rápido", "")
    tanque(ax, 6.6, 0.6, 2.4, 1.4, 0.55, C_LENTO, "L · lento", "")

    flecha(ax, (0.9, 6.5), (0.9, 3.3), C_AGUA)
    etiqueta(ax, 1.15, 5.4, "P", "lluvia de cuenca", C_AGUA, ha="left")
    flecha(ax, (2.7, 3.3), (3.4, 4.9), C_ET)
    etiqueta(ax, 3.6, 6.3, "E", "ET real   (parámetro: LP)\nE = min[W, ETp·f]\nf = min(1, W/(LP·FC))", C_ET, ha="left")
    flecha(ax, (3.2, 2.4), (6.5, 4.1), C_AGUA)
    etiqueta(ax, 4.85, 2.05, "R + X", "R = P·(SM/FC)^β\nparámetro: β\nX = exceso sobre FC", C_AGUA)
    flecha(ax, (6.95, 3.85), (6.95, 2.55), C_AGUA)
    etiqueta(ax, 7.15, 3.4, "D", "D = min(PERC, U*)\nparámetro: PERC", C_AGUA, ha="left")

    # Cascada de Nash: n tanques pequenos en fila sobre el flujo rapido qr
    flecha(ax, (9.1, 4.6), (9.75, 4.6), C_RAPIDO)
    ax.text(9.42, 4.75, "qr", ha="center", va="bottom", fontsize=13, fontweight="bold", color=C_RAPIDO)
    x0, ancho, paso = 9.85, 0.62, 0.95
    for i, nivel in enumerate([0.55, 0.4, 0.28]):
        tanque(ax, x0 + i * paso, 4.25, ancho, 0.7, nivel, C_NASH, "", "")
        if i < 2:
            flecha(ax, (x0 + i * paso + ancho + 0.02, 4.45), (x0 + (i + 1) * paso - 0.02, 4.45), C_NASH, lw=1.8)
    ax.text(x0 + 3 * paso - 0.15, 4.6, "…", fontsize=16, color=C_NASH, va="center")
    ax.text(x0 + 1.25, 5.25, "cascada de Nash · n tanques", ha="center", va="bottom", fontsize=12,
            fontweight="bold", color=C_TEXTO)
    ax.text(x0 + 1.5, 4.1, "cada tanque suelta S/k por día: el agua tarda\nen cruzar los n tanques (retraso medio n·k)",
            ha="center", va="top", fontsize=10.2, color=C_TEXTO)

    # Salidas al rio
    flecha(ax, (x0 + 3 * paso + 0.25, 4.45), (14.2, 3.55), C_NASH)
    flecha(ax, (9.2, 1.4), (14.2, 2.55), C_LENTO)
    etiqueta(ax, 11.6, 1.35, "qb", "qb = k2·L*   (sin tránsito)\nparámetro: k2", C_LENTO)
    rio(ax, 14.85, 3.05, "q = qr transitado + qb")

    ax.text(0.6, 0.12, "Un día: R, X y E salen de SM; D, qr y qb de U y L; qr pasa por la cascada, qb no. "
            "Todo en mm/día. Niveles ilustrativos.", fontsize=9.5, color="#4a5560", ha="left")

    # Panel de abajo: que le hace la cascada a un pulso de qr (ejemplo ilustrativo n = 2, k = 1 dia, pulso de 10 mm)
    pesos = pesos_ejemplo(n=2, k_dias=1.0, n_dias=6)
    dias = list(range(len(pesos)))
    sale = [10.0 * w for w in pesos]
    ax_ej.bar([d - 0.2 for d in dias], [10.0] + [0.0] * (len(dias) - 1), width=0.38, color=C_RAPIDO,
              label="qr que sale de U (entra a la cascada)")
    ax_ej.bar([d + 0.2 for d in dias], sale, width=0.38, color=C_NASH, label="qr que llega al río (sale de la cascada)")
    for d, v in zip(dias, sale):
        ax_ej.text(d + 0.2, v + 0.2, f"{v:.1f}", ha="center", va="bottom", fontsize=9, color=C_TEXTO)
    ax_ej.set_xticks(dias)
    ax_ej.set_xticklabels(["día t"] + [f"t+{d}" for d in dias[1:]], fontsize=10)
    ax_ej.set_ylabel("mm", fontsize=10)
    ax_ej.set_ylim(0, 11.5)
    ax_ej.spines[["top", "right"]].set_visible(False)
    ax_ej.legend(fontsize=9.5, frameon=False, loc="upper right")
    ax_ej.set_title("Qué hace la cascada: un pulso de 10 mm de qr en el día t (ejemplo n = 2, k = 1 día). "
                    "Sale el mismo volumen (10 mm), pero repartido en varios días: más tarde y más bajo.",
                    fontsize=10.2, loc="left", color=C_TEXTO)
    fig.tight_layout()
    return fig


def dibujar_m4():
    """M4a/M4b: cada unidad es un M2 con Nash completo (mismo paso_m2) con su propia P_i y ETp_i.

    El caudal en San Gil es la suma de los caudales de las unidades pesados por area: q = sum_i (A_i/A) q_i.
    Como los pesos suman 1, si el balance cierra en cada unidad cierra en la cuenca.
    """
    import pandas as pd

    unidades = pd.read_csv(RAIZ / "resultados/m4/coberturas_mapbiomas_unidades.csv")
    n_u = len(unidades)
    fig, ax = plt.subplots(figsize=(13.0, 6.4))
    ax.set_xlim(0, 13.0)
    ax.set_ylim(0, 6.6)
    ax.axis("off")

    ancho, sep = 1.75, 2.1
    x_ini = (13.0 - (n_u - 1) * sep - ancho) / 2
    for i, fila in unidades.iterrows():
        x = x_ini + i * sep
        # Entradas propias de la unidad
        flecha(ax, (x + 0.45, 5.75), (x + 0.45, 4.75), C_AGUA, lw=2.0)
        ax.text(x + 0.35, 5.8, "P_i", ha="right", va="bottom", fontsize=11, fontweight="bold", color=C_AGUA)
        flecha(ax, (x + 1.3, 4.75), (x + 1.3, 5.75), C_ET, lw=2.0)
        ax.text(x + 1.4, 5.8, "E_i", ha="left", va="bottom", fontsize=11, fontweight="bold", color=C_ET)
        # Una unidad = M2 completo (SM, U, L) + Nash, dibujado en miniatura
        tanque(ax, x, 3.55, ancho, 1.15, 0.6, C_SUELO, "", "")
        ax.text(x + ancho / 2, 4.1, "SM_i", ha="center", va="center", fontsize=10, color="white", fontweight="bold")
        tanque(ax, x, 2.55, ancho * 0.48, 0.75, 0.6, C_RAPIDO, "", "")
        ax.text(x + ancho * 0.24, 2.76, "U_i", ha="center", va="center", fontsize=9.5, color="white", fontweight="bold")
        tanque(ax, x + ancho * 0.52, 2.55, ancho * 0.48, 0.75, 0.6, C_LENTO, "", "")
        ax.text(x + ancho * 0.76, 2.76, "L_i", ha="center", va="center", fontsize=9.5, color="white", fontweight="bold")
        ax.text(x + ancho / 2, 2.35, "+ Nash en qr_i", ha="center", va="top", fontsize=9.5, color=C_NASH)
        nombre = str(fila["nombre"]).split(" (")[0]
        ax.text(x + ancho / 2, 6.45, f"{nombre}\nA_i/A = {fila['peso']:.2f}", ha="center", va="top",
                fontsize=9.5, color=C_TEXTO, fontweight="bold")
        # Salida de la unidad hacia la suma ponderada
        flecha(ax, (x + ancho / 2, 1.95), (6.5, 1.05), C_RIO, lw=1.6)
        ax.text(x + ancho / 2, 1.85, "q_i", ha="center", va="top", fontsize=10.5, fontweight="bold", color=C_RIO)

    ax.text(6.5, 0.75, "q San Gil = Σ (A_i/A)·q_i", ha="center", va="center", fontsize=13, fontweight="bold",
            color=C_RIO, bbox=dict(boxstyle="round,pad=0.35", fc="#fff6d8", ec=C_RIO, lw=1.6))
    ax.text(0.15, 0.2, "M4a: los mismos parámetros de M2 con Nash en todas las unidades; solo cambian P_i y ETp_i.   "
            "M4b: FC_i = λ·AWC_i (suelos) y LP_i según coberturas.",
            fontsize=9.8, color=C_TEXTO, ha="left")
    ax.text(0.15, -0.1, "Cada unidad llama al mismo paso_m2. Como los pesos suman 1, si cada unidad cierra su balance, "
            "la cuenca también. Niveles ilustrativos.", fontsize=9.5, color="#4a5560", ha="left")
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    SALIDA.mkdir(exist_ok=True)
    for nombre, dibujar in (("esquema_m1", dibujar_m1), ("esquema_m2_nash", dibujar_m2_nash),
                            ("esquema_m4", dibujar_m4)):
        fig = dibujar()
        for ext in ("pdf", "png", "svg"):
            fig.savefig(SALIDA / f"{nombre}.{ext}", dpi=200, facecolor="white", bbox_inches="tight")
        plt.close(fig)
        print("->", ", ".join(f"figuras/{nombre}.{e}" for e in ("pdf", "png", "svg")))

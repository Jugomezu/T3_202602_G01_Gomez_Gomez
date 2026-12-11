"""Figuras del informe a partir de resultados ya guardados en `resultados/` (no corre ni calibra ningun modelo).

Cada figura lee las series diarias o las tablas que ya produjeron los scripts 10-23 y solo las dibuja. Asi el
informe muestra exactamente lo que esta en los CSV, y cualquier cifra de una figura se puede revisar en su archivo.

Figuras (en figuras/, PDF para LaTeX y PNG para revisar):
- fig_balance_anual: P (IMERG, PL y media), q, P - q y ETp por ano de la seccion 2 (D-S2a).
- fig_series_m2_v1: estados y flujos sincronizados de M2 V1 en 2011-2012 (bloque B): P, ETp y E, SM, U y L, q.
- fig_hidrogramas: q observado contra M1 V1, M2 V1, M2 KGE y M2 con Nash (2011, ano humedo, y 2015, ano seco).
- fig_fdc: curvas de duracion en el bloque B (mismos dias con Q observado).
- fig_ciclo_mensual: q medio mensual observado y simulado en B, con P y ETp.
- fig_sensibilidad: cambio porcentual de q medio, caudal alto, caudal bajo y ET de M2 (6.2, H16), y M1 en P y ETp.
- fig_equifinalidad: parametros de los 61 juegos aceptables (H17) y envolventes 5-95 % de q, ET y SM en B (D-M2d).

Uso: python codigo/25_figuras_informe.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # dibuja a archivo, sin ventana
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
RES = RAIZ / "resultados"
SALIDA = RAIZ / "figuras"

# Bloques del protocolo (D-M1e)
INICIO_B, FIN_B = "2011-01-01", "2022-12-31"

# Un color fijo por serie en todas las figuras
COLORES = {"obs": "#1b1f24", "M1 V1": "#e07a1f", "M2 V1": "#2a7fd6", "M2 KGE": "#2c9c8a", "M2 Nash": "#b03a8c"}
ARCHIVOS = {
    "M1 V1": RES / "m1" / "m1_v1_diaria.csv",
    "M2 V1": RES / "m2" / "m2_V1_diaria.csv",
    "M2 KGE": RES / "m2" / "m2_KGE_diaria.csv",
    "M2 Nash": RES / "m2" / "m2_NASH_diaria.csv",
}

plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3, "axes.spines.top": False,
                     "axes.spines.right": False})


def guardar(fig, nombre):
    fig.savefig(SALIDA / f"{nombre}.pdf", bbox_inches="tight")
    fig.savefig(SALIDA / f"{nombre}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("figura:", nombre)


def leer_diaria(nombre):
    """Serie diaria de un modelo con la columna q_sim; con Nash el caudal que sale al rio es q_t (qr transitado + qb)."""
    tabla = pd.read_csv(ARCHIVOS[nombre], parse_dates=["fecha"], index_col="fecha")
    columna_q = "q_t" if nombre == "M2 Nash" else "q"
    tabla["q_sim"] = tabla[columna_q]
    return tabla


def fig_balance_anual():
    anual = pd.read_csv(RES / "balance" / "balance_anual_por_ano.csv")
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    x = np.arange(len(anual))
    ax.bar(x - 0.3, anual.P_imerg, 0.2, label="P IMERG", color="#9cc3ea")
    ax.bar(x - 0.1, anual.P_pl, 0.2, label="P pluviometros", color="#4f8fcf")
    ax.bar(x + 0.1, anual.q_obs, 0.2, label="q observado", color="#1b1f24")
    ax.bar(x + 0.3, anual.et_residual_mm, 0.2, label="P - q (media de P)", color="#e07a1f")
    ax.plot(x, anual.ETp, "s-", color="#c0392b", ms=3.5, lw=1, label="ETp Penman-Monteith (FAO-56)")
    ax.set_xticks(x, anual.ano.astype(str), rotation=45)
    ax.set_ylabel("mm/ano")
    ax.set_ylim(0, None)
    ax.legend(ncol=3, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, 1.22))
    guardar(fig, "fig_balance_anual")


def fig_series_m2_v1():
    m2 = leer_diaria("M2 V1").loc["2011-01-01":"2012-12-31"]
    fig, ejes = plt.subplots(5, 1, figsize=(7.5, 8.5), sharex=True)
    ejes[0].bar(m2.index, m2.P, width=1.0, color="#4f8fcf")
    ejes[0].invert_yaxis()  # la lluvia cae desde arriba, como en un hietograma
    ejes[0].set_ylabel("P (mm/dia)")
    ejes[1].plot(m2.index, m2.ETp, color="#c0392b", lw=0.8, label="ETp")
    ejes[1].plot(m2.index, m2.E, color="#e07a1f", lw=0.8, label="E real")
    ejes[1].set_ylabel("mm/dia")
    ejes[1].legend(fontsize=7, loc="upper right")
    ejes[2].plot(m2.index, m2.SM, color="#a0693a", lw=1)
    ejes[2].axhline(0.75 * 800, color="#a0693a", ls=":", lw=0.8)  # LP*FC de V1: debajo de esta linea E < ETp
    ejes[2].set_ylabel("SM (mm)")
    ejes[2].set_ylim(0, 820)
    ejes[3].plot(m2.index, m2.U, color="#3b82d6", lw=0.8, label="U (rapido)")
    ejes[3].plot(m2.index, m2.L, color="#6b5fd1", lw=1, label="L (lento)")
    ejes[3].set_ylabel("mm")
    ejes[3].legend(fontsize=7, loc="upper right")
    ejes[4].plot(m2.index, m2.q_obs, color=COLORES["obs"], lw=0.9, label="q observado")
    ejes[4].plot(m2.index, m2.q_sim, color=COLORES["M2 V1"], lw=0.9, label="q M2 V1")
    ejes[4].plot(m2.index, m2.qb, color="#6b5fd1", lw=0.7, ls="--", label="qb (flujo base)")
    ejes[4].set_ylabel("q (mm/dia)")
    ejes[4].legend(fontsize=7, loc="upper right")
    for eje, letra in zip(ejes, "abcde"):
        eje.text(0.005, 0.92, f"({letra})", transform=eje.transAxes, fontsize=8, va="top")
    guardar(fig, "fig_series_m2_v1")


def fig_hidrogramas():
    series = {nombre: leer_diaria(nombre) for nombre in ARCHIVOS}
    fig, ejes = plt.subplots(2, 1, figsize=(7.5, 5.6))
    for eje, (inicio, fin, rotulo) in zip(ejes, [("2011-01-01", "2011-12-31", "2011 (ano humedo)"),
                                                 ("2015-01-01", "2015-12-31", "2015 (ano seco)")]):
        obs = series["M2 V1"].loc[inicio:fin, "q_obs"]
        eje.plot(obs.index, obs, color=COLORES["obs"], lw=1.3, label="observado")
        for nombre, tabla in series.items():
            tramo = tabla.loc[inicio:fin]
            eje.plot(tramo.index, tramo.q_sim, color=COLORES[nombre], lw=0.8, label=nombre)
        eje.set_ylabel("q (mm/dia)")
        eje.set_title(rotulo, fontsize=9, loc="left")
    ejes[0].legend(ncol=5, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, 1.28))
    fig.tight_layout()
    guardar(fig, "fig_hidrogramas")


def fig_fdc():
    series = {nombre: leer_diaria(nombre).loc[INICIO_B:FIN_B] for nombre in ARCHIVOS}
    con_q = series["M2 V1"].q_obs.notna()  # mismos dias con Q para todas las curvas
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    curvas = {"observado": series["M2 V1"].q_obs[con_q]}
    curvas.update({nombre: tabla.q_sim[con_q] for nombre, tabla in series.items()})
    for nombre, serie in curvas.items():
        ordenada = np.sort(serie.to_numpy())[::-1]
        excedencia_pct = 100 * np.arange(1, len(ordenada) + 1) / (len(ordenada) + 1)  # posicion de Weibull
        color = COLORES["obs"] if nombre == "observado" else COLORES[nombre]
        ax.plot(excedencia_pct, ordenada, color=color, lw=1.6 if nombre == "observado" else 1, label=nombre)
    ax.set_yscale("log")
    ax.set_xlabel("Porcentaje del tiempo en que se iguala o excede (%)")
    ax.set_ylabel("q (mm/dia, escala log)")
    ax.legend(fontsize=7.5)
    guardar(fig, "fig_fdc")


def fig_ciclo_mensual():
    series = {nombre: leer_diaria(nombre).loc[INICIO_B:FIN_B] for nombre in ARCHIVOS}
    base = series["M2 V1"]
    con_q = base.q_obs.notna()
    meses = np.arange(1, 13)
    fig, ejes = plt.subplots(2, 1, figsize=(6.5, 5.2), sharex=True)
    ejes[0].bar(meses - 0.2, base.P.groupby(base.index.month).mean(), 0.4, color="#4f8fcf", label="P")
    ejes[0].bar(meses + 0.2, base.ETp.groupby(base.index.month).mean(), 0.4, color="#c0392b", label="ETp")
    ejes[0].set_ylabel("mm/dia")
    ejes[0].legend(fontsize=7.5)
    obs_mes = base.q_obs[con_q].groupby(base.index[con_q].month).mean()
    ejes[1].plot(meses, obs_mes, "o-", color=COLORES["obs"], lw=1.6, label="observado")
    for nombre, tabla in series.items():
        sim_mes = tabla.q_sim[con_q].groupby(tabla.index[con_q].month).mean()
        ejes[1].plot(meses, sim_mes, ".-", color=COLORES[nombre], lw=1, label=nombre)
    ejes[1].set_ylabel("q medio (mm/dia)")
    ejes[1].set_xticks(meses, ["E", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"])
    ejes[1].legend(fontsize=7, ncol=3)
    guardar(fig, "fig_ciclo_mensual")


def fig_sensibilidad():
    m2 = pd.read_csv(RES / "m2" / "sensibilidad_m2.csv")
    m1 = pd.read_csv(RES / "m1" / "sensibilidad_m1.csv")
    m2 = m2[m2.perturbacion != "base"]
    m1 = m1[m1.perturbacion != "base"]
    rotulos = [f"{p} x{f:g}" for p, f in zip(m2.perturbacion, m2.factor)]
    columnas = [("d_q_medio_pct", "q medio"), ("d_Q5_excedencia_alto_pct", "caudal alto (Q5 exc.)"),
                ("d_Q95_excedencia_bajo_pct", "caudal bajo (Q95 exc.)"), ("d_ET_real_pct", "ET real")]
    fig, ejes = plt.subplots(1, 2, figsize=(7.5, 5.2), gridspec_kw={"width_ratios": [3, 1.2]})
    y = np.arange(len(m2))
    for i, (columna, rotulo) in enumerate(columnas):
        ejes[0].barh(y + (i - 1.5) * 0.2, m2[columna], 0.2, label=rotulo)
    ejes[0].set_yticks(y, rotulos, fontsize=7.5)
    ejes[0].invert_yaxis()
    ejes[0].axvline(0, color="k", lw=0.6)
    ejes[0].set_xlabel("cambio frente a M2 V1 sin perturbar (%)")
    ejes[0].set_title("M2 (V1)", fontsize=9, loc="left")
    ejes[0].legend(fontsize=7, loc="lower right")
    y1 = np.arange(len(m1))
    for i, (columna, rotulo) in enumerate(columnas):
        ejes[1].barh(y1 + (i - 1.5) * 0.2, m1[columna], 0.2)
    ejes[1].set_yticks(y1, [f"{p} x{f:g}" for p, f in zip(m1.perturbacion, m1.factor)], fontsize=7.5)
    ejes[1].invert_yaxis()
    ejes[1].axvline(0, color="k", lw=0.6)
    ejes[1].set_xlabel("cambio frente a M1 V1 (%)")
    ejes[1].set_title("M1 (V1)", fontsize=9, loc="left")
    fig.tight_layout()
    guardar(fig, "fig_sensibilidad")


def fig_equifinalidad():
    muestra = pd.read_csv(RES / "m2" / "equifinalidad_muestra.csv")
    validos = muestra[muestra.k2_menor_k1]
    aceptables = validos[validos.aceptable]
    rangos = pd.read_csv(RAIZ / "parametros" / "rangos_M2.csv")
    envolvente = pd.read_csv(RES / "m2" / "equifinalidad_envolventes_B.csv", parse_dates=["fecha"],
                             index_col="fecha").loc["2015-01-01":"2016-12-31"]
    fig = plt.figure(figsize=(7.5, 8.8))
    rejilla = fig.add_gridspec(5, 3, height_ratios=[1, 1, 1.1, 1.1, 1.1], hspace=0.65, wspace=0.35)
    parametros = ["FC", "beta", "LP", "PERC", "k1", "k2"]
    for i, nombre in enumerate(parametros):
        eje = fig.add_subplot(rejilla[i // 3, i % 3])
        # cada punto es un juego del hipercubo latino: gris los validos, azul los aceptables (NSE en A >= umbral)
        eje.scatter(validos[nombre], validos.NSE_A, s=2, color="#b0b7bf", label="validos")
        eje.scatter(aceptables[nombre], aceptables.NSE_A, s=6, color=COLORES["M2 V1"], label="aceptables")
        fila = rangos[rangos.parametro == nombre].iloc[0]
        eje.set_xlim(fila.minimo, fila.maximo)  # todo el rango muestreado, para ver cuanto ocupan los aceptables
        eje.set_ylim(0.3, 0.65)
        eje.set_xlabel(nombre)
        if i % 3 == 0:
            eje.set_ylabel("NSE en A")
    for fila_rejilla, (variable, unidad) in zip([2, 3, 4], [("q", "mm/dia"), ("ET", "mm/dia"), ("SM", "mm")]):
        eje = fig.add_subplot(rejilla[fila_rejilla, :])
        eje.fill_between(envolvente.index, envolvente[f"{variable}_min"], envolvente[f"{variable}_max"],
                         color="#d6e6f7", label="min-max")
        eje.fill_between(envolvente.index, envolvente[f"{variable}_p05"], envolvente[f"{variable}_p95"],
                         color="#8fb8e6", label="envolvente 5-95 %")
        eje.plot(envolvente.index, envolvente[f"{variable}_mediana"], color=COLORES["M2 V1"], lw=0.8, label="mediana")
        if variable == "q":
            eje.plot(envolvente.index, envolvente.q_obs, color=COLORES["obs"], lw=0.8, label="observado")
        eje.set_ylabel(f"{variable} ({unidad})")
        eje.legend(fontsize=7, ncol=4, loc="upper right")
    guardar(fig, "fig_equifinalidad")


if __name__ == "__main__":
    SALIDA.mkdir(exist_ok=True)
    fig_balance_anual()
    fig_series_m2_v1()
    fig_hidrogramas()
    fig_fdc()
    fig_ciclo_mensual()
    fig_sensibilidad()
    fig_equifinalidad()

"""Firmas hidrologicas (seccion 6.1 del enunciado): observado contra M1 V1, M2 V1 y M2 con cascada de Nash.

No recalibra nada: lee las series diarias ya simuladas con los parametros calibrados.
Periodo de comparacion: bloque B de validacion (2011-2022), solo los dias con caudal observado, para que todos los
modelos se evaluen sobre los mismos dias (seccion 02 del enunciado: periodo comun).

Firmas que pide 6.1:
  - curva de duracion y caudales Q5, Q50, Q95 (caudal excedido el 5, 50 y 95 % del tiempo)
  - ciclo mensual medio
  - coeficiente de escorrentia (q / P)
  - recesiones (constante de recesion diaria)
  - caudales maximos diarios de cada ano
  - hidrogramas de periodos representativos (un ano humedo y uno seco, de los terciles de P del enunciado 5.1)
  - indice de flujo base (BFI) del observado con filtro de Lyne-Hollick (el mismo de la T1 y del script 17),
    comparado con la parte lenta simulada de M2 (qb / q). M1 tiene un solo tanque: no separa lento y rapido.
    El BFI con filtro es una separacion numerica, no una medicion del agua subterranea (lo advierte 6.1).

Lee: resultados/m1/m1_v1_diaria.csv, resultados/m2/m2_V1_diaria.csv, resultados/m2/m2_NASH_diaria.csv
Salidas: resultados/firmas/*.csv y figuras/firmas_*.png
Uso: python codigo/26_firmas_hidrologicas.py            (series reales)
     python codigo/26_firmas_hidrologicas.py sintetico  (prueba con las series de caudal fabricado; sufijo _sintetico)
"""
import sys

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import forzantes as f  # noqa: E402

SUFIJO = "_sintetico" if len(sys.argv) > 1 and sys.argv[1] == "sintetico" else ""
SALIDA = f.RAIZ / "resultados/firmas"
FIGURAS = f.RAIZ / "figuras"
INICIO_B, FIN_B = "2011-01-01", "2022-12-31"   # bloque de validacion (D-M1e)
ANO_HUMEDO, ANO_SECO = 2011, 2015               # de los terciles de P anual del enunciado 5.1 (script 17), dentro de B
DIAS_MIN_RECESION = 5                           # una recesion cuenta si el caudal baja al menos 5 dias seguidos
DIAS_DESPUES_PICO = 2                           # se quitan los 2 primeros dias: ahi todavia sale escorrentia rapida

# (nombre en figuras, archivo, columna del caudal total, columna del flujo lento o None)
MODELOS = [
    ("M1 V1", f"resultados/m1/m1_v1_diaria{SUFIJO}.csv", "q", None),
    ("M2 V1", f"resultados/m2/m2_V1_diaria{SUFIJO}.csv", "q", "qb"),
    ("M2 Nash", f"resultados/m2/m2_NASH_diaria{SUFIJO}.csv", "q_t", "qb"),
]
COLORES = {"Observado": "black", "M1 V1": "#1f77b4", "M2 V1": "#d62728", "M2 Nash": "#2ca02c"}


def leer_series():
    """Una tabla con P, q_obs y el caudal (y flujo lento) de cada modelo, en el bloque B."""
    tabla = None
    for nombre, archivo, col_q, col_lento in MODELOS:
        sim = pd.read_csv(f.RAIZ / archivo, parse_dates=["fecha"], index_col="fecha")
        if tabla is None:
            tabla = sim[["P", "q_obs"]].copy()
        tabla[nombre] = sim[col_q]
        if col_lento is not None:
            tabla[nombre + " lento"] = sim[col_lento]
    return tabla.loc[INICIO_B:FIN_B]


def curva_duracion(q_mm_dia):
    """Caudales ordenados de mayor a menor y su probabilidad de excedencia (Weibull: i / (n + 1))."""
    q_ordenado = np.sort(q_mm_dia.dropna().values)[::-1]
    excedencia_pct = 100 * np.arange(1, len(q_ordenado) + 1) / (len(q_ordenado) + 1)
    return excedencia_pct, q_ordenado


def caudal_excedido(q_mm_dia, pct):
    """Q_pct = caudal que se iguala o supera el pct % del tiempo (percentil 100 - pct)."""
    return float(np.percentile(q_mm_dia.dropna(), 100 - pct))


def constante_recesion(q_mm_dia):
    """Mediana de q(t+1)/q(t) en los tramos donde el caudal baja al menos DIAS_MIN_RECESION dias seguidos.

    En un tanque lineal q(t+1) = k * q(t), asi que este cociente es la constante de recesion: cerca de 1 = el rio
    se vacia despacio (agua lenta), lejos de 1 = se vacia rapido.
    """
    valores = q_mm_dia.values
    cocientes = []
    tramo = []
    for t in range(1, len(valores)):
        baja = valores[t] < valores[t - 1] and not np.isnan(valores[t]) and not np.isnan(valores[t - 1])
        if baja:
            tramo.append(valores[t] / valores[t - 1])
            continue
        if len(tramo) >= DIAS_MIN_RECESION:
            cocientes.extend(tramo[DIAS_DESPUES_PICO:])
        tramo = []
    if len(tramo) >= DIAS_MIN_RECESION:
        cocientes.extend(tramo[DIAS_DESPUES_PICO:])
    return float(np.median(cocientes)), len(cocientes)


def lyne_hollick(q_mm_dia, alfa=0.925):
    """Filtro de Lyne-Hollick, 3 pasadas (adelante, atras, adelante), igual al del script 17. Devuelve el flujo base."""
    def pasada(x):
        rapido = np.zeros_like(x)
        for i in range(1, len(x)):
            rapido[i] = min(x[i], max(0.0, alfa * rapido[i - 1] + (1 + alfa) / 2 * (x[i] - x[i - 1])))
        return x - rapido
    return pasada(pasada(pasada(q_mm_dia)[::-1])[::-1])


def bfi_filtro(q_mm_dia, margen_dias=10):
    """BFI con filtro sobre tramos continuos de al menos 30 dias, sin los 10 primeros y ultimos dias de cada tramo
    (el filtro arranca y termina mal en los bordes). Igual al del script 17."""
    hay_dato = q_mm_dia.notna()
    numero_tramo = (hay_dato != hay_dato.shift()).cumsum()   # cambia de numero cada vez que empieza o acaba un hueco
    base_mm = total_mm = 0.0
    for _, tramo in q_mm_dia[hay_dato].groupby(numero_tramo[hay_dato]):
        if len(tramo) >= 30:
            base_mm += lyne_hollick(tramo.values)[margen_dias:-margen_dias].sum()
            total_mm += tramo.values[margen_dias:-margen_dias].sum()
    return base_mm / total_mm


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    serie = leer_series()
    con_q = serie.q_obs.notna()
    nombres = ["Observado"] + [m[0] for m in MODELOS]
    columna = {"Observado": "q_obs", **{m[0]: m[0] for m in MODELOS}}
    # los modelos se miden solo en los dias que tienen observado: mismo periodo para todos
    q_mismos_dias = {n: serie[columna[n]].where(con_q) for n in nombres}

    # --- tabla resumen de firmas ---
    p_mm = serie.P[con_q].sum()
    filas = []
    for n in nombres:
        q = q_mismos_dias[n]
        k_recesion, n_dias_recesion = constante_recesion(q)
        maximos_anuales = q.groupby(q.index.year).max()
        fila = {"serie": n,
                "q_medio_mm_dia": q.mean(),
                "Q5_mm_dia": caudal_excedido(q, 5),
                "Q50_mm_dia": caudal_excedido(q, 50),
                "Q95_mm_dia": caudal_excedido(q, 95),
                "Q5_sobre_Q95": caudal_excedido(q, 5) / caudal_excedido(q, 95),   # que tan "plano" es el regimen
                "coef_escorrentia": q.sum() / p_mm,                                 # q / P en los mismos dias
                "k_recesion_dia": k_recesion,
                "dias_en_recesion": n_dias_recesion,
                "max_anual_mediano_mm_dia": maximos_anuales.median(),
                "BFI_filtro_LH": bfi_filtro(q)}
        lento = n + " lento"
        fila["lento_sobre_q_modelo"] = serie[lento][con_q].sum() / q.sum() if lento in serie else np.nan
        filas.append(fila)
    firmas = pd.DataFrame(filas).set_index("serie")
    # error relativo de cada modelo frente al observado (en %), para leer rapido quien se aleja y hacia donde
    for c in ["q_medio_mm_dia", "Q5_mm_dia", "Q50_mm_dia", "Q95_mm_dia", "coef_escorrentia", "max_anual_mediano_mm_dia",
              "BFI_filtro_LH"]:
        firmas[c + "_err_pct"] = 100 * (firmas[c] / firmas.loc["Observado", c] - 1)
    firmas.round(4).to_csv(SALIDA / f"firmas_resumen{SUFIJO}.csv")

    # --- ciclo mensual medio y maximos anuales ---
    ciclo = pd.DataFrame({n: q_mismos_dias[n].groupby(q_mismos_dias[n].index.month).mean() for n in nombres})
    ciclo.index.name = "mes"
    ciclo.round(4).to_csv(SALIDA / f"firmas_ciclo_mensual{SUFIJO}.csv")
    maximos = pd.DataFrame({n: q_mismos_dias[n].groupby(q_mismos_dias[n].index.year).max() for n in nombres})
    maximos.index.name = "ano"
    maximos.round(4).to_csv(SALIDA / f"firmas_maximos_anuales{SUFIJO}.csv")

    # --- curva de duracion (tabla con excedencias fijas) ---
    excedencias = [1, 5, 10, 20, 30, 50, 70, 80, 90, 95, 99]
    curvas = pd.DataFrame({n: [caudal_excedido(q_mismos_dias[n], e) for e in excedencias] for n in nombres},
                          index=pd.Index(excedencias, name="excedencia_pct"))
    curvas.round(4).to_csv(SALIDA / f"firmas_curva_duracion{SUFIJO}.csv")
    # la misma curva cada 0.5 % de excedencia, para dibujarla completa
    excedencias_finas = np.arange(0.5, 100, 0.5)
    curva_fina = pd.DataFrame({n: [caudal_excedido(q_mismos_dias[n], e) for e in excedencias_finas] for n in nombres})
    curva_fina.insert(0, "exc", excedencias_finas)
    curva_fina.round(4).to_csv(SALIDA / f"firmas_curva_duracion_fina{SUFIJO}.csv", index=False)
    # serie diaria del bloque B (observado con sus huecos), para el hidrograma con zoom
    hidrograma = serie[["q_obs"] + [m[0] for m in MODELOS]].rename(columns={"q_obs": "Observado"}).round(3)
    hidrograma.insert(0, "fecha", hidrograma.index.strftime("%Y-%m-%d"))
    hidrograma.to_csv(SALIDA / f"firmas_hidrograma_B{SUFIJO}.csv", index=False)

    # --- figuras (una por firma; apiladas en vertical cuando son varias) ---
    plt.rcParams.update({"font.size": 12})

    fig, ax = plt.subplots(figsize=(9, 6))
    for n in nombres:
        exc, qo = curva_duracion(q_mismos_dias[n])
        ax.plot(exc, qo, color=COLORES[n], lw=2.2 if n == "Observado" else 1.5, label=n)
    for e in (5, 50, 95):
        ax.axvline(e, color="grey", ls=":", lw=1)
    ax.set_yscale("log")
    ax.set_xlabel("Probabilidad de excedencia (%)")
    ax.set_ylabel("q (mm/dia, escala log)")
    ax.set_title("Curva de duracion, validacion 2011-2022 (dias con Q observado)")
    ax.grid(alpha=0.3, which="both")
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIGURAS / f"firmas_curva_duracion{SUFIJO}.png", dpi=150)
    plt.close(fig)

    fig, axes = plt.subplots(2, 1, figsize=(9, 9))
    meses = ["E", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]
    for n in nombres:
        axes[0].plot(ciclo.index, ciclo[n], "o-", color=COLORES[n], lw=2.2 if n == "Observado" else 1.5, label=n)
    axes[0].set_xticks(range(1, 13), meses)
    axes[0].set_ylim(bottom=0)
    axes[0].set_ylabel("q medio (mm/dia)")
    axes[0].set_title("Ciclo mensual medio, 2011-2022")
    axes[0].grid(alpha=0.3)
    axes[0].legend()
    for n in nombres:
        axes[1].plot(maximos.index, maximos[n], "o-", color=COLORES[n], lw=2.2 if n == "Observado" else 1.5, label=n)
    axes[1].set_ylim(bottom=0)
    axes[1].set_ylabel("q maximo diario del ano (mm/dia)")
    axes[1].set_title("Caudal maximo diario de cada ano")
    axes[1].grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURAS / f"firmas_ciclo_y_maximos{SUFIJO}.png", dpi=150)
    plt.close(fig)

    fig, axes = plt.subplots(2, 1, figsize=(11, 9))
    for ax, ano, rotulo in ((axes[0], ANO_HUMEDO, "humedo"), (axes[1], ANO_SECO, "seco")):
        tramo = slice(f"{ano}-01-01", f"{ano}-12-31")
        for n in nombres:
            ax.plot(serie.loc[tramo].index, serie.loc[tramo, columna[n]], color=COLORES[n],
                    lw=1.8 if n == "Observado" else 1.1, label=n)
        ax.set_ylim(bottom=0)
        ax.set_ylabel("q (mm/dia)")
        ax.set_title(f"Hidrograma {ano} (ano {rotulo})")
        ax.grid(alpha=0.3)
    axes[0].legend(ncol=4)
    fig.tight_layout()
    fig.savefig(FIGURAS / f"firmas_hidrogramas{SUFIJO}.png", dpi=150)
    plt.close(fig)

    print(firmas.round(3).T.to_string())


if __name__ == "__main__":
    main()

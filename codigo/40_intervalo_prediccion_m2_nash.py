"""Intervalo de prediccion del 95 % de M2 con cascada de Nash (modelo recomendado, D-REC1), con cobertura verificada.

Por que: las envolventes de equifinalidad (H17, D-M2d) solo muestran cuanto cambia q entre juegos de parametros
aceptables. No incluyen el error del modelo ni de los datos, asi que no son intervalos de confianza ni de prediccion
(retroalimentacion T2). Aqui se agrega un modelo del error y se COMPRUEBA la cobertura en datos que no se usaron.

Metodo (hipotesis H24, D-IP1):
 1. Incertidumbre de parametros: hipercubo latino (semilla 42) de los 8 parametros de M2 con Nash dentro de
    parametros/rangos_M2.csv, con k2 < k1. Aceptable: NSE en el bloque A (1999-2010) >= NSE optimo de Nash en A - 0.06
    (mismo criterio de H17).
 2. Modelo del error, ajustado SOLO en el bloque A con el juego optimo de Nash (calibracion_NASH.csv):
        e_t = ln(q_obs + c) - ln(q_sim + c)            c = 0.1 mm/dia (mismo offset del logNSE, D-M1d)
        e_t - mu = phi * (e_{t-1} - mu) + eta_t        AR(1): el error de hoy se parece al de ayer
        eta_t ~ Normal(0, sigma_eta)                   ruido nuevo de cada dia
    En log, el error es proporcional al caudal (un 20 % de error en una crecida pesa igual que en estiaje).
 3. Montecarlo en el bloque B (2011-2022): cada miembro toma un juego aceptable al azar y una serie de error AR(1);
        q_mc = (q_sim_juego + c) * exp(e_t) - c        (se recorta en 0)
    El intervalo del 95 % es, dia a dia, el percentil 2.5 y 97.5 de los miembros.
 4. Cobertura: fraccion de dias de B con caudal observado dentro del intervalo; por clase de caudal (10 % mas alto,
    10 % mas bajo, resto), por lado (arriba / abajo) y por temporada. Contraste: cobertura de la banda solo de parametros
    y sensibilidad con innovaciones remuestreadas de los residuos de A (sin suponer normalidad).
Si la cobertura de B queda cerca de 95 % se puede llamar "intervalo de prediccion del 95 % con cobertura verificada";
si no, se reporta la cobertura real y no se llama asi.

Exige hipotesis/H24_intervalo_prediccion.md sin PENDIENTE y con commit (3B.2).
Uso: python codigo/40_intervalo_prediccion_m2_nash.py
Salidas (resultados/m2/): ip_muestra_parametros.csv, ip_modelo_error.csv, ip_cobertura.csv, ip_banda_B_diaria.csv,
  ip_resumen.csv; figura en figuras/ip_m2_nash_B.png
"""
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy.stats import qmc

import forzantes as f
from metricas import OFFSET_LOG_MM_DIA, nse
from modelo_m2 import PARAMETROS
from nash import simular_m2_nash

SEMILLA = 42                     # misma semilla de H17 (D-M2c)
N_LHS = 20000                    # juegos de parametros muestreados (8 parametros con Nash)
N_MC = 2000                      # miembros del Montecarlo
MARGEN_NSE = 0.06                # criterio de aceptables de H17
NOMINAL = 0.95
C_MM_DIA = OFFSET_LOG_MM_DIA     # 0.1 mm/dia
NOMBRES = [*PARAMETROS, "n_nash", "k_nash"]
A, B = ("1999-01-01", "2010-12-31"), ("2011-01-01", "2022-12-31")
HIPOTESIS = "H24_intervalo_prediccion.md"
SALIDA = f.RAIZ / "resultados/m2"
FIGURAS = f.RAIZ / "figuras"
FZ = None


def registrada():
    ruta = f.RAIZ / "hipotesis" / HIPOTESIS
    sin_commit = subprocess.run(["git", "status", "--porcelain", str(ruta)], cwd=f.RAIZ,
                                capture_output=True, text=True).stdout.strip()
    return ruta.exists() and "PENDIENTE" not in ruta.read_text(encoding="utf-8") and not sin_commit


def leer_forzantes():
    return pd.read_csv(f.RAIZ / "resultados/forzantes/forzantes_cuenca_diaria.csv", parse_dates=["fecha"],
                       index_col="fecha")


def simular_q(fz, d):
    """Caudal total de M2 con Nash (mm/dia), 1998-2022; 1998 es calentamiento con SM0 = FC/2, U0 = L0 = 0."""
    par = {p: d[p] for p in PARAMETROS}
    sim = simular_m2_nash(fz.P, fz.ETp, par, d["n_nash"], d["k_nash"], SM0=par["FC"] / 2, U0=0.0, L0=0.0)
    return sim.q_t.to_numpy()


def _iniciar():
    global FZ
    FZ = leer_forzantes()


def _nse_bloque_A(args):
    """NSE en A de un trozo de juegos (cada proceso del Pool lee los forzantes una vez)."""
    filas, en_A, q_obs_A = args
    return [nse(simular_q(FZ, dict(zip(NOMBRES, fila)))[en_A], q_obs_A) for fila in filas]


def muestrear_parametros(fz, en_A, nse_optimo_A):
    """Paso 1: hipercubo latino y juegos aceptables (mismo criterio de H17, ahora con los 8 parametros)."""
    rangos = pd.read_csv(f.RAIZ / "parametros/rangos_M2.csv", index_col="parametro").loc[NOMBRES]
    u = qmc.LatinHypercube(d=len(NOMBRES), seed=SEMILLA).random(N_LHS)   # puntos repartidos parejo en [0, 1]^8
    x = qmc.scale(u, rangos.minimo.to_numpy(), rangos.maximo.to_numpy())  # llevados a los rangos del CSV
    muestra = pd.DataFrame(x, columns=NOMBRES)
    muestra["k2_menor_k1"] = muestra.k2 < muestra.k1
    muestra["NSE_A"] = np.nan
    validos = muestra.index[muestra.k2_menor_k1]
    trozos = np.array_split(validos, max(1, len(validos) // 500))
    q_obs_A = fz.q_obs.to_numpy()[en_A]
    with Pool(initializer=_iniciar) as pool:
        resultados = pool.map(_nse_bloque_A, [([tuple(muestra.loc[t, NOMBRES]) for t in trozo], en_A, q_obs_A)
                                              for trozo in trozos])
    muestra.loc[validos, "NSE_A"] = np.concatenate(resultados)
    umbral_nse = nse_optimo_A - MARGEN_NSE
    muestra["aceptable"] = muestra.NSE_A >= umbral_nse
    return muestra, umbral_nse


def ajustar_error(q_obs, q_sim):
    """Paso 2: residuos en log y su AR(1), con pares de dias consecutivos con dato (bloque A)."""
    e_dia = np.log(q_obs + C_MM_DIA) - np.log(q_sim + C_MM_DIA)
    e_ayer, e_hoy = e_dia[:-1], e_dia[1:]
    con_par = ~np.isnan(e_ayer) & ~np.isnan(e_hoy)
    mu = np.nanmean(e_dia)                                                   # sesgo medio en log
    phi = np.sum((e_hoy[con_par] - mu) * (e_ayer[con_par] - mu)) / np.sum((e_ayer[con_par] - mu) ** 2)
    eta = (e_hoy[con_par] - mu) - phi * (e_ayer[con_par] - mu)               # innovaciones
    sigma_eta = eta.std(ddof=1)
    # autocorrelacion de las innovaciones solo entre dias seguidos del calendario (auditoria 3B.3: antes se
    # emparejaban por posicion y se saltaban los huecos de q observado)
    eta_dia = np.full(len(e_hoy), np.nan)
    eta_dia[con_par] = eta
    seguidos = ~np.isnan(eta_dia[:-1]) & ~np.isnan(eta_dia[1:])
    eta_ayer, eta_hoy = eta_dia[:-1][seguidos], eta_dia[1:][seguidos]
    eta_z = (eta - eta.mean()) / eta.std()
    diagnostico = {"mu_log": mu, "phi": phi, "sigma_eta_log": sigma_eta,
                   "sigma_e_log": float(np.nanstd(e_dia, ddof=1)),
                   "sigma_e_estacionaria_log": sigma_eta / np.sqrt(1 - phi ** 2),
                   "autocorr_lag1_innovaciones": float(np.corrcoef(eta_ayer, eta_hoy)[0, 1]),
                   "asimetria_innovaciones": float(np.mean(eta_z ** 3)),
                   "curtosis_exceso_innovaciones": float(np.mean(eta_z ** 4) - 3),
                   "pares_dias_A": int(con_par.sum())}
    return diagnostico, eta


def series_error(n_dias, n_series, mu, phi, sigma_eta, rng, innovaciones=None):
    """Series AR(1) del error en log. Arrancan de la distribucion estacionaria (sin memoria de A).
    Si se pasan innovaciones, se remuestrean de ellas (bootstrap) en vez de sacarlas de una normal."""
    e = np.empty((n_series, n_dias))
    sigma_estacionaria = sigma_eta / np.sqrt(1 - phi ** 2)
    if innovaciones is None:
        eta = rng.normal(0.0, sigma_eta, size=(n_series, n_dias))
    else:
        eta = rng.choice(innovaciones - innovaciones.mean(), size=(n_series, n_dias), replace=True)
    e[:, 0] = mu + rng.normal(0.0, sigma_estacionaria, n_series)
    for t in range(1, n_dias):
        e[:, t] = mu + phi * (e[:, t - 1] - mu) + eta[:, t]                  # ec. AR(1)
    return e


def cobertura(q_obs, inferior, superior, mascara=None):
    """Fraccion de dias con dato dentro de [inferior, superior], y fracciones por encima y por debajo."""
    con_dato = ~np.isnan(q_obs)
    if mascara is not None:
        con_dato &= mascara
    o, lo, hi = q_obs[con_dato], inferior[con_dato], superior[con_dato]
    return {"dias": int(con_dato.sum()), "dentro": float(np.mean((o >= lo) & (o <= hi))),
            "por_encima": float(np.mean(o > hi)), "por_debajo": float(np.mean(o < lo))}


def tabla_cobertura(nombre, q_obs, inferior, superior, fechas):
    """Cobertura global, por clase de caudal observado y por temporada."""
    q10_alto, q10_bajo = np.nanpercentile(q_obs, 90), np.nanpercentile(q_obs, 10)
    temporadas = {"DEF": [12, 1, 2], "MAM": [3, 4, 5], "JJA": [6, 7, 8], "SON": [9, 10, 11]}
    grupos = {"todos": None,
              "altos_10pct": q_obs >= q10_alto,
              "bajos_10pct": q_obs <= q10_bajo,
              "medios": (q_obs > q10_bajo) & (q_obs < q10_alto)}
    grupos.update({t: np.isin(fechas.month, m) for t, m in temporadas.items()})
    filas = []
    for grupo, mascara in grupos.items():
        filas.append({"banda": nombre, "grupo": grupo, **cobertura(q_obs, inferior, superior, mascara)})
    return filas


def banda(miembros):
    """Percentiles 2.5 y 97.5 y mediana, dia a dia, entre miembros del Montecarlo."""
    p_inf, p_sup = 100 * (1 - NOMINAL) / 2, 100 * (1 + NOMINAL) / 2
    return (np.percentile(miembros, p_inf, axis=0), np.median(miembros, axis=0),
            np.percentile(miembros, p_sup, axis=0))


def figura(fechas, q_obs, inferior, mediana, superior, inf_par, sup_par, cob):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    FIGURAS.mkdir(parents=True, exist_ok=True)
    fig, ejes = plt.subplots(2, 1, figsize=(11, 8))
    ventanas = [(fechas[0], fechas[-1]), (pd.Timestamp("2017-01-01"), pd.Timestamp("2017-12-31"))]
    for eje, (ini, fin) in zip(ejes, ventanas):
        en = (fechas >= ini) & (fechas <= fin)
        eje.fill_between(fechas[en], inferior[en], superior[en], color="#9ecae1", label="Intervalo 95 % (parametros + error)")
        eje.fill_between(fechas[en], inf_par[en], sup_par[en], color="#3182bd", alpha=0.7, label="Solo parametros (2.5-97.5)")
        eje.plot(fechas[en], q_obs[en], "k.", ms=1.5 if en.sum() > 1000 else 3, label="q observado")
        eje.set_yscale("log")
        eje.set_ylabel("q (mm/dia)")
    ejes[0].set_title(f"M2 con Nash, bloque B 2011-2022: cobertura {100 * cob:.1f} % (nominal 95 %)")
    ejes[1].set_title("Detalle 2017")
    ejes[0].legend(loc="lower left", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIGURAS / "ip_m2_nash_B.png", dpi=150)


def main():
    if not registrada():
        sys.exit(f"Falta la hipotesis: hipotesis/{HIPOTESIS} con texto y commit antes de correr (3B.2).")
    fz = leer_forzantes()
    fechas = fz.index
    en_A = np.asarray((fechas >= A[0]) & (fechas <= A[1]))
    en_B = np.asarray((fechas >= B[0]) & (fechas <= B[1]))
    q_obs = fz.q_obs.to_numpy()
    rng = np.random.default_rng(SEMILLA)

    # juego optimo de Nash (D-REC1)
    cal = pd.read_csv(SALIDA / "calibracion_NASH.csv", index_col=0)["valor"]
    optimo = {p: float(cal[p]) for p in NOMBRES}
    q_optimo = simular_q(fz, optimo)
    nse_optimo_A = nse(q_optimo[en_A], q_obs[en_A])

    # 1. parametros
    muestra, umbral_nse = muestrear_parametros(fz, en_A, nse_optimo_A)
    aceptables = muestra[muestra.aceptable].reset_index(drop=True)
    muestra.round(6).to_csv(SALIDA / "ip_muestra_parametros.csv", index=False)
    print(f"aceptables: {len(aceptables)} de {N_LHS} (umbral NSE A {umbral_nse:.3f})")
    q_juegos_B = np.array([simular_q(fz, dict(aceptables.loc[i, NOMBRES]))[en_B] for i in range(len(aceptables))])

    # 2. error (solo bloque A, juego optimo)
    diag, innovaciones = ajustar_error(q_obs[en_A], q_optimo[en_A])
    pd.Series(diag).to_frame("valor").to_csv(SALIDA / "ip_modelo_error.csv")
    print(pd.Series(diag).round(4).to_string())

    # 3. Montecarlo en B: juego al azar + serie de error
    n_B = int(en_B.sum())
    juego_de_miembro = rng.integers(0, len(aceptables), N_MC)
    q_base = q_juegos_B[juego_de_miembro]
    e_normal = series_error(n_B, N_MC, diag["mu_log"], diag["phi"], diag["sigma_eta_log"], rng)
    e_bootstrap = series_error(n_B, N_MC, diag["mu_log"], diag["phi"], diag["sigma_eta_log"], rng, innovaciones)
    miembros = np.maximum((q_base + C_MM_DIA) * np.exp(e_normal) - C_MM_DIA, 0.0)        # paso 3
    miembros_bs = np.maximum((q_base + C_MM_DIA) * np.exp(e_bootstrap) - C_MM_DIA, 0.0)
    inferior, mediana, superior = banda(miembros)
    inf_bs, _, sup_bs = banda(miembros_bs)
    inf_par, _, sup_par = banda(q_juegos_B)                                               # solo parametros

    # mismo procedimiento en A (comprobacion: alli se ajusto el error, deberia dar ~95 %)
    q_juegos_A = np.array([simular_q(fz, dict(aceptables.loc[i, NOMBRES]))[en_A] for i in range(len(aceptables))])
    e_A = series_error(int(en_A.sum()), N_MC, diag["mu_log"], diag["phi"], diag["sigma_eta_log"], rng)
    inf_A, _, sup_A = banda(np.maximum((q_juegos_A[juego_de_miembro] + C_MM_DIA) * np.exp(e_A) - C_MM_DIA, 0.0))

    # 4. cobertura
    q_obs_B, fechas_B = q_obs[en_B], fechas[en_B]
    filas = (tabla_cobertura("parametros_mas_error_normal", q_obs_B, inferior, superior, fechas_B)
             + tabla_cobertura("parametros_mas_error_bootstrap", q_obs_B, inf_bs, sup_bs, fechas_B)
             + tabla_cobertura("solo_parametros", q_obs_B, inf_par, sup_par, fechas_B))
    cob = pd.DataFrame(filas)
    cob.insert(0, "bloque", "B")
    cob_A = pd.DataFrame(tabla_cobertura("parametros_mas_error_normal", q_obs[en_A], inf_A, sup_A, fechas[en_A]))
    cob_A.insert(0, "bloque", "A")
    cob = pd.concat([cob, cob_A], ignore_index=True)
    cob.round(4).to_csv(SALIDA / "ip_cobertura.csv", index=False)

    diaria = pd.DataFrame({"q_obs": q_obs_B, "q_optimo": q_optimo[en_B], "ip_inf": inferior, "ip_mediana": mediana,
                           "ip_sup": superior, "par_inf": inf_par, "par_sup": sup_par}, index=fechas_B)
    diaria.round(5).to_csv(SALIDA / "ip_banda_B_diaria.csv")

    global_B = cob[(cob.bloque == "B") & (cob.banda == "parametros_mas_error_normal") & (cob.grupo == "todos")].iloc[0]
    resumen = {"semilla": SEMILLA, "juegos_lhs": N_LHS, "validos_k2_menor_k1": int(muestra.k2_menor_k1.sum()),
               "aceptables": len(aceptables), "NSE_optimo_A": nse_optimo_A, "umbral_NSE_A": umbral_nse,
               "miembros_mc": N_MC, "cobertura_B": global_B.dentro, "por_encima_B": global_B.por_encima,
               "por_debajo_B": global_B.por_debajo,
               "ancho_rel_medio_B": float(np.mean(superior - inferior) / np.mean(mediana)),
               "ancho_rel_medio_B_solo_parametros": float(np.mean(sup_par - inf_par) / np.mean(mediana)),
               **{k: v for k, v in diag.items()}}
    pd.Series(resumen).to_frame("valor").to_csv(SALIDA / "ip_resumen.csv")
    pd.set_option("display.width", 200)
    print(cob.round(3).to_string())
    print(pd.Series(resumen).to_string())
    figura(fechas_B, q_obs_B, inferior, mediana, superior, inf_par, sup_par, global_B.dentro)


if __name__ == "__main__":
    main()

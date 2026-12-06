"""Metricas de desempeno (seccion 5 del enunciado). Todas reciben caudal simulado y observado en mm/dia.

Solo se usan los dias con caudal observado: los huecos de Q no se rellenan (cuentan como "sin dato", no como 0).
Si una metrica no se puede calcular (p. ej. varianza observada nula), devuelve NaN y la razon queda en
`metricas_todas(...)["indefinidas"]`.
"""
import numpy as np

OFFSET_LOG_MM_DIA = 0.1   # offset comun y explicito del log-NSE, igual para todos los modelos (D-M1d)


def _pares(q_sim_mm_dia, q_obs_mm_dia):
    """Quita los dias sin caudal observado (o sin simulacion) y devuelve dos arreglos alineados."""
    sim = np.asarray(q_sim_mm_dia, dtype=float)
    obs = np.asarray(q_obs_mm_dia, dtype=float)
    con_dato = ~np.isnan(sim) & ~np.isnan(obs)
    return sim[con_dato], obs[con_dato]


def nse(q_sim_mm_dia, q_obs_mm_dia):
    """Nash-Sutcliffe: 1 = perfecto; 0 = igual que usar la media observada; < 0 = peor que la media."""
    sim, obs = _pares(q_sim_mm_dia, q_obs_mm_dia)
    error_cuadratico = np.sum((sim - obs) ** 2)
    varianza_obs = np.sum((obs - obs.mean()) ** 2)
    return np.nan if varianza_obs == 0 else 1 - error_cuadratico / varianza_obs


def kge(q_sim_mm_dia, q_obs_mm_dia):
    """Kling-Gupta (2009): combina correlacion r, razon de variabilidad alfa y razon de medias beta."""
    sim, obs = _pares(q_sim_mm_dia, q_obs_mm_dia)
    if obs.std() == 0 or sim.std() == 0 or obs.mean() == 0:
        return np.nan
    r = np.corrcoef(sim, obs)[0, 1]
    alfa = sim.std() / obs.std()
    beta = sim.mean() / obs.mean()
    return 1 - np.sqrt((r - 1) ** 2 + (alfa - 1) ** 2 + (beta - 1) ** 2)


def pbias(q_sim_mm_dia, q_obs_mm_dia):
    """Sesgo porcentual. Positivo = el modelo SOBREESTIMA el volumen (convencion del enunciado)."""
    sim, obs = _pares(q_sim_mm_dia, q_obs_mm_dia)
    return np.nan if obs.sum() == 0 else 100 * (sim.sum() - obs.sum()) / obs.sum()


def mae(q_sim_mm_dia, q_obs_mm_dia):
    """Error absoluto medio, mm/dia."""
    sim, obs = _pares(q_sim_mm_dia, q_obs_mm_dia)
    return np.mean(np.abs(sim - obs))


def log_nse(q_sim_mm_dia, q_obs_mm_dia, offset_mm_dia=OFFSET_LOG_MM_DIA):
    """NSE de log(q + offset): pesa los caudales bajos (recesiones, estiaje)."""
    sim, obs = _pares(q_sim_mm_dia, q_obs_mm_dia)
    return nse(np.log(sim + offset_mm_dia), np.log(obs + offset_mm_dia))


def metricas_todas(q_sim_mm_dia, q_obs_mm_dia):
    sim, obs = _pares(q_sim_mm_dia, q_obs_mm_dia)
    salida = {"NSE": nse(sim, obs), "KGE": kge(sim, obs), "PBIAS_pct": pbias(sim, obs), "MAE_mm_dia": mae(sim, obs),
              "logNSE": log_nse(sim, obs), "dias_con_q": int(len(obs))}
    salida["indefinidas"] = ";".join(k for k, v in salida.items() if isinstance(v, float) and np.isnan(v))
    return salida

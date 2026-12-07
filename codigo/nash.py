"""Cascada de Nash sobre el flujo rapido de M2 (enunciado T3, seccion 4.1). Paso diario, mm/dia.

n embalses lineales iguales en serie, cada uno con constante k (dias). Hidrograma unitario instantaneo:
    h(t) = t**(n-1) * exp(-t/k) / (k**n * Gamma(n))         (densidad gamma con forma n y escala k)
Pesos integrados en dt = 1 dia: el qr que sale de U el dia i se reparte en los dias i, i+1, ... con
    w_j = F(j+1) - F(j),   F = distribucion gamma acumulada            (j = 0, 1, 2, ...)
La cola se corta cuando lo que falta es < tol (explicito) y los pesos se normalizan para que sumen 1.
El retardo medio del pulso es n*k; el pico del IUH esta en (n-1)*k.
El flujo base qb no se transita.

Balance: el agua que aun va por la cascada al final del dia t es
    T(t) = sum_{i<=t} qr_i * (1 - W_{t-i}),   W = pesos acumulados
y se cumple  qr(t) - qr_transitado(t) = T(t) - T(t-1).
"""
import numpy as np
import pandas as pd
from scipy.stats import gamma

from modelo_m2 import simular_m2

TOL_COLA = 1e-6   # fraccion del pulso que se deja de transitar al cortar la cola (antes de normalizar)


def pesos_nash(n, k, tol=TOL_COLA):
    """Pesos diarios de la cascada (suman 1). n > 0 (puede ser no entero), k > 0 en dias."""
    if n <= 0 or k <= 0 or not (0 < tol < 0.01):
        raise ValueError(f"parametros de Nash invalidos: n={n}, k={k}, tol={tol}")
    m = 1
    while gamma.sf(m, a=n, scale=k) > tol:        # sf = 1 - F: lo que falta por salir despues del dia m
        m += 1
    F = gamma.cdf(np.arange(m + 1), a=n, scale=k)
    w = np.diff(F)
    return w / w.sum()


def transitar(qr, w):
    """Convoluciona qr (mm/dia) con los pesos w. Devuelve (qr_transitado, almacenamiento_en_transito)."""
    qr = np.asarray(qr, dtype=float)
    if np.isnan(qr).any() or (qr < 0).any():
        raise ValueError("qr con huecos o negativo")
    salida = np.convolve(qr, w)[: len(qr)]
    transito = np.convolve(qr, 1.0 - np.cumsum(w))[: len(qr)]   # T(t) = sum qr_i (1 - W_{t-i}), formula directa
    return salida, transito


def simular_m2_nash(P, ETp, par, n, k, SM0=0.0, U0=0.0, L0=0.0, tol=TOL_COLA):
    """M2 con la cascada de Nash sobre qr. Agrega qr_t (qr transitado), T (agua en transito) y q_t = qr_t + qb."""
    sim = simular_m2(P, ETp, par, SM0=SM0, U0=U0, L0=L0)
    w = pesos_nash(n, k, tol)
    sim["qr_t"], sim["T"] = transitar(sim.qr.values, w)
    sim["T_ini"] = np.r_[0.0, sim["T"].values[:-1]]
    sim["q_t"] = sim.qr_t + sim.qb
    return sim

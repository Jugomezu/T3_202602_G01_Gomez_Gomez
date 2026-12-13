"""Pruebas fisicas de M1 (3A.4). Correr:  pytest codigo/pruebas"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from modelo_m1 import paso_m1, simular_m1   # noqa: E402
from balance import residuo_diario, resumen  # noqa: E402


def test_sin_lluvia_ni_agua_no_aparece_nada():
    sim = simular_m1(np.zeros(30), np.zeros(30), k=0.3, Sc=100)
    assert (sim[["E", "q", "S"]] == 0).all().all()


def test_sin_lluvia_con_etp_tanque_vacio():
    sim = simular_m1(np.zeros(30), np.full(30, 5.0), k=0.3, Sc=100)
    assert (sim[["E", "q", "S"]] == 0).all().all()


def test_etp_mayor_que_el_agua_no_saca_agua_que_no_hay():
    S, E, q = paso_m1(S=1.0, P=0.5, ETp=50.0, k=0.5, Sc=1.0)   # W = 1.5 >= Sc: E = min(1.5, 50) = 1.5
    assert E == pytest.approx(1.5) and q == 0 and S == 0


def test_estados_nunca_negativos_con_forzante_extremo():
    rng = np.random.default_rng(42)
    P = rng.exponential(5, 3000) * (rng.random(3000) < 0.4)
    sim = simular_m1(P, rng.uniform(0, 20, 3000), k=0.99, Sc=10)
    assert (sim[["E", "q", "S"]] >= 0).all().all()


def test_balance_cierra_cada_dia():
    rng = np.random.default_rng(42)
    P = rng.exponential(8, 5000) * (rng.random(5000) < 0.5)
    sim = simular_m1(P, rng.uniform(2, 5, 5000), k=0.05, Sc=200, S0=30)
    r = resumen(residuo_diario([sim.P], [sim.E, sim.q], sim.S_ini, sim.S))
    assert r["cierra"], r


def test_recesion_sin_entradas_es_geometrica():
    sim = simular_m1(np.zeros(10), np.zeros(10), k=0.2, Sc=100, S0=100)
    assert sim.S.values == pytest.approx(100 * 0.8 ** np.arange(1, 11))


def test_entradas_invalidas_dan_error_no_se_recortan():
    with pytest.raises(ValueError):
        paso_m1(S=0, P=-1, ETp=2, k=0.1, Sc=100)
    with pytest.raises(ValueError):
        paso_m1(S=0, P=1, ETp=2, k=1.5, Sc=100)
    with pytest.raises(ValueError):
        simular_m1(pd.Series([1.0, np.nan]), [2.0, 2.0], k=0.1, Sc=100)

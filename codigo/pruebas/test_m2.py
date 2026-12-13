"""Pruebas fisicas de M2 (3A.4). Correr:  pytest codigo/pruebas"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from modelo_m2 import paso_m2, simular_m2   # noqa: E402
from balance import residuo_diario, resumen  # noqa: E402

PAR = {"FC": 200.0, "beta": 2.0, "LP": 0.7, "PERC": 2.0, "k1": 0.2, "k2": 0.02}


def balances(sim):
    """Residuo diario por tanque y total, calculado con las series guardadas (independiente de paso_m2)."""
    return {
        "suelo": residuo_diario([sim.P], [sim.R, sim.X, sim.E], sim.SM_ini, sim.SM),
        "rapido": residuo_diario([sim.R, sim.X], [sim.D, sim.qr], sim.U_ini, sim.U),
        "lento": residuo_diario([sim.D], [sim.qb], sim.L_ini, sim.L),
        "total": residuo_diario([sim.P], [sim.E, sim.q], sim.SM_ini + sim.U_ini + sim.L_ini,
                                sim.SM + sim.U + sim.L),
    }


def test_sin_lluvia_sin_et_sin_agua_no_aparece_nada():
    sim = simular_m2(np.zeros(30), np.zeros(30), PAR)
    assert (sim.drop(columns=["P", "ETp"]) == 0).all().all()


def test_sin_lluvia_sin_et_el_caudal_sale_solo_del_almacenamiento():
    sim = simular_m2(np.zeros(60), np.zeros(60), PAR, SM0=120, U0=30, L0=80)
    assert (sim.R == 0).all() and (sim.E == 0).all() and (sim.SM == 120).all()   # el suelo no drena sin lluvia
    vaciado = (120 + 30 + 80) - (sim.SM + sim.U + sim.L).iloc[-1]
    assert sim.q.sum() == pytest.approx(vaciado, abs=1e-9)


def test_etp_mayor_que_el_agua_no_saca_agua_que_no_hay():
    d = paso_m2(SM=1.0, U=0, L=0, P=0.5, ETp=50.0, **PAR)
    assert d["E"] <= 1.5 and min(d.values()) >= 0
    sim = simular_m2(np.zeros(100), np.full(100, 30.0), PAR, SM0=150, U0=5, L0=5)
    assert (sim[["SM", "U", "L", "E"]] >= 0).all().all()


def test_mismo_pulso_suelo_seco_y_humedo():
    seco = paso_m2(SM=0.0, U=0, L=0, P=40.0, ETp=0, **PAR)
    humedo = paso_m2(SM=PAR["FC"], U=0, L=0, P=40.0, ETp=0, **PAR)
    assert seco["R"] == 0 and seco["SM"] == 40.0 and seco["q"] == 0        # (0/FC)^beta = 0: todo se queda
    assert humedo["R"] == 40.0 and humedo["SM"] == PAR["FC"]               # (FC/FC)^beta = 1: todo recarga
    medio = paso_m2(SM=100.0, U=0, L=0, P=40.0, ETp=0, **PAR)
    assert medio["R"] == pytest.approx(40 * 0.5 ** 2)                     # R = P (SM/FC)^beta = 10 mm


def test_exceso_por_saturacion_va_al_tanque_rapido():
    d = paso_m2(SM=190.0, U=0, L=0, P=100.0, ETp=0, **{**PAR, "beta": 6.0})
    W = 190 + 100 - d["R"]
    assert d["X"] == pytest.approx(W - PAR["FC"]) and d["SM"] == PAR["FC"]


def test_sin_percolacion_el_lento_solo_drena():
    sim = simular_m2(np.full(50, 10.0), np.full(50, 2.0), {**PAR, "PERC": 0.0}, SM0=150, L0=40)
    assert (sim.D == 0).all()
    assert sim.L.values == pytest.approx(40 * (1 - PAR["k2"]) ** np.arange(1, 51))


def test_estados_y_flujos_no_negativos_con_forzante_extremo():
    rng = np.random.default_rng(42)
    P = rng.exponential(10, 5000) * (rng.random(5000) < 0.4)
    sim = simular_m2(P, rng.uniform(0, 20, 5000), {**PAR, "FC": 20, "beta": 0.5, "k1": 0.99, "k2": 0.3})
    assert (sim >= 0).all().all() and (sim.SM <= 20).all()


# Dos series al azar distintas: 42 (la semilla del repo) y 43 (la siguiente), para no probar con una sola serie
@pytest.mark.parametrize("semilla", [42, 43])
def test_balance_cierra_cada_dia_en_cada_tanque(semilla):
    rng = np.random.default_rng(semilla)
    P = rng.exponential(8, 9000) * (rng.random(9000) < 0.6)
    sim = simular_m2(P, rng.uniform(2, 5, 9000), PAR, SM0=100, U0=10, L0=60)
    for tanque, res in balances(sim).items():
        r = resumen(res)
        assert r["cierra"], (tanque, r)


def test_entradas_invalidas_dan_error_no_se_recortan():
    with pytest.raises(ValueError):
        paso_m2(SM=0, U=0, L=0, P=-1, ETp=2, **PAR)
    with pytest.raises(ValueError):
        paso_m2(SM=250, U=0, L=0, P=1, ETp=2, **PAR)            # SM inicial > FC
    with pytest.raises(ValueError):
        paso_m2(SM=0, U=0, L=0, P=1, ETp=2, **{**PAR, "k2": 0.3, "k1": 0.2})   # k2 >= k1
    with pytest.raises(ValueError):
        simular_m2(pd.Series([1.0, np.nan]), [2.0, 2.0], PAR)

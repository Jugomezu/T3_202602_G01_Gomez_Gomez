"""Pruebas de las metricas con casos que se pueden hacer a mano. Correr: pytest codigo/pruebas"""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from metricas import kge, log_nse, mae, metricas_todas, nse, pbias   # noqa: E402

OBS = np.array([1.0, 2.0, 3.0, 4.0])


def test_simulacion_perfecta():
    assert nse(OBS, OBS) == 1 and kge(OBS, OBS) == pytest.approx(1) and pbias(OBS, OBS) == 0 and mae(OBS, OBS) == 0
    assert log_nse(OBS, OBS) == 1


def test_usar_la_media_da_nse_cero():
    assert nse(np.full(4, OBS.mean()), OBS) == pytest.approx(0)


def test_pbias_positivo_si_sobreestima():
    assert pbias(OBS * 1.1, OBS) == pytest.approx(10)


def test_huecos_de_q_no_cuentan_como_cero():
    obs = np.array([1.0, np.nan, 3.0, 4.0])
    sim = np.array([1.0, 99.0, 3.0, 4.0])
    assert nse(sim, obs) == 1 and metricas_todas(sim, obs)["dias_con_q"] == 3


def test_metrica_indefinida_se_reporta():
    m = metricas_todas(np.array([1.0, 2.0]), np.array([2.0, 2.0]))
    assert np.isnan(m["NSE"]) and "NSE" in m["indefinidas"]

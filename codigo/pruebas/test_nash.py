"""Pruebas de la cascada de Nash (4.1). Correr:  pytest codigo/pruebas"""
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import gamma

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nash import pesos_nash, transitar, simular_m2_nash   # noqa: E402
from balance import residuo_diario, resumen              # noqa: E402

PAR = {"FC": 200.0, "beta": 2.0, "LP": 0.7, "PERC": 2.0, "k1": 0.2, "k2": 0.02}


@pytest.mark.parametrize("n,k", [(1, 0.5), (2, 1.0), (3.5, 0.8), (5, 2.0)])
def test_pesos_suman_uno_y_retardo_medio_es_el_del_iuh(n, k):
    w = pesos_nash(n, k)
    j = np.arange(len(w))
    assert w.sum() == pytest.approx(1, abs=1e-12) and (w >= 0).all()
    # el dia j recibe lo que sale en [j, j+1): la media de j es E[floor(t)] = sum_{m>=1} P(t > m)
    assert (j * w).sum() == pytest.approx(gamma.sf(np.arange(1, 400), a=n, scale=k).sum(), abs=1e-4)   # 1e-4: efecto del corte de la cola
    if n >= 2:   # con n >= 2 eso queda a menos de 0.05 dias de n k - 0.5 (con n = 1 y k = 0.5 la diferencia es 0.16)
        assert (j * w).sum() + 0.5 == pytest.approx(n * k, abs=0.05)


def test_un_embalse_es_exponencial():
    w = pesos_nash(1, 2.0)
    assert w[1] / w[0] == pytest.approx(np.exp(-1 / 2.0))


def test_k_muy_pequeno_no_retrasa():
    w = pesos_nash(1, 0.01)
    assert w[0] == pytest.approx(1, abs=1e-9)


def test_pulso_unitario_devuelve_los_pesos_y_conserva_masa():
    qr = np.zeros(60); qr[0] = 10.0
    w = pesos_nash(3, 1.5)
    s, T = transitar(qr, w)
    assert s[: len(w)] == pytest.approx(10 * w) and s.sum() == pytest.approx(10)
    assert T[-1] == pytest.approx(0, abs=1e-12) and (T >= -1e-12).all()


def test_balance_de_la_cascada_y_del_modelo_completo():
    rng = np.random.default_rng(42)
    P = rng.exponential(8, 6000) * (rng.random(6000) < 0.6)
    sim = simular_m2_nash(P, rng.uniform(2, 5, 6000), PAR, n=2.5, k=1.2, SM0=100, U0=10, L0=60)
    cascada = residuo_diario([sim.qr], [sim.qr_t], sim.T_ini, sim["T"])
    assert resumen(cascada)["cierra"], resumen(cascada)
    total = residuo_diario([sim.P], [sim.E, sim.q_t],
                           sim.SM_ini + sim.U_ini + sim.L_ini + sim.T_ini, sim.SM + sim.U + sim.L + sim["T"])
    assert resumen(total)["cierra"], resumen(total)


def test_el_flujo_base_no_se_transita_y_el_volumen_no_cambia():
    rng = np.random.default_rng(42)
    P = rng.exponential(8, 3000) * (rng.random(3000) < 0.6)
    sim = simular_m2_nash(P, np.full(3000, 3.0), PAR, n=2, k=1)
    assert np.allclose(sim.q_t - sim.qr_t, sim.qb, rtol=0, atol=1e-12)
    assert sim.q_t.sum() + sim["T"].iloc[-1] == pytest.approx(sim.q.sum())


def test_entradas_invalidas_dan_error():
    with pytest.raises(ValueError):
        pesos_nash(0, 1)
    with pytest.raises(ValueError):
        pesos_nash(2, -1)
    with pytest.raises(ValueError):
        transitar([1.0, -0.5], pesos_nash(2, 1))

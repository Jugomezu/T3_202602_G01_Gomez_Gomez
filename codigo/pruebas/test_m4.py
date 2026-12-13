"""Pruebas fisicas de M4a (3A.4): 6 unidades identicas reproducen exactamente simular_m2. Correr: pytest codigo/pruebas"""
import importlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from modelo_m2 import simular_m2  # noqa: E402
from nash import simular_m2_nash  # noqa: E402

m4_mod = importlib.import_module("36_modelos_m4a_m4b")

PAR_PRUEBA = {"FC": 350.0, "beta": 1.6, "LP": 0.65, "PERC": 3.2, "k1": 0.22, "k2": 0.05}
NASH_PRUEBA = (3.5, 0.35)


def _datos_identicos(n_dias=180):
    """Genera 6 unidades con distinta area pero lluvia y ETp identicas."""
    rng = np.random.default_rng(12345)
    fechas = pd.date_range("2015-01-01", periods=n_dias, freq="D")
    p = pd.Series(np.where(rng.random(n_dias) < 0.45, rng.exponential(12.0, n_dias), 0.0), index=fechas)
    etp = pd.Series(3.2 + 0.6 * np.sin(np.linspace(0, 4 * np.pi, n_dias)), index=fechas)

    pesos = [0.30, 0.28, 0.16, 0.09, 0.08, 0.09]
    unidades_df = pd.DataFrame({
        "unidad_id": [f"U{i+1}" for i in range(6)],
        "peso": pesos,
    })
    partes = [
        pd.DataFrame({"fecha": fechas, "unidad_id": f"U{i+1}", "p_mm": p.values, "etp_mm": etp.values})
        for i in range(6)
    ]
    forz_u = pd.concat(partes, ignore_index=True)
    return p, etp, unidades_df, forz_u


def test_m4a_unidades_identicas_reproduce_m2_sin_nash():
    p, etp, unidades_df, forz_u = _datos_identicos()
    ref = simular_m2(p, etp, PAR_PRUEBA, SM0=0.0, U0=0.0, L0=0.0)
    params_u = {uid: PAR_PRUEBA for uid in unidades_df["unidad_id"]}

    agg, _, bal = m4_mod.correr_semidistribuido(forz_u, unidades_df, params_u, nash_par=None)
    assert bal["cierra"]
    for col_m4, col_m2 in [("q_total", "q"), ("E", "E"), ("SM", "SM"), ("U", "U"), ("L", "L"), ("qr", "qr"), ("qb", "qb")]:
        err = float(np.max(np.abs(agg[col_m4].values - ref[col_m2].values)))
        assert err < 1e-12, f"Diferencia en {col_m4}: {err}"


def test_m4a_unidades_identicas_reproduce_m2_con_nash():
    p, etp, unidades_df, forz_u = _datos_identicos()
    ref = simular_m2_nash(p, etp, PAR_PRUEBA, *NASH_PRUEBA, SM0=0.0, U0=0.0, L0=0.0)
    params_u = {uid: PAR_PRUEBA for uid in unidades_df["unidad_id"]}

    agg, _, bal = m4_mod.correr_semidistribuido(forz_u, unidades_df, params_u, nash_par=NASH_PRUEBA)
    assert bal["cierra"]
    for col_m4, col_m2 in [("q_total", "q_t"), ("qr_t", "qr_t"), ("T", "T"), ("E", "E"), ("SM", "SM"), ("U", "U"), ("L", "L")]:
        err = float(np.max(np.abs(agg[col_m4].values - ref[col_m2].values)))
        assert err < 1e-12, f"Diferencia con Nash en {col_m4}: {err}"

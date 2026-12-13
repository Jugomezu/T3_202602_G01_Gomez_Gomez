"""Balance de masa de un tanque, calculado aparte con las series guardadas (3.6 y 3B.3).

residuo(t) = P - E - q - (S_fin - S_ini) - perdidas_externas      (mm/dia)
Sirve para cualquier compartimiento: se le pasan sus entradas, salidas y estados.
"""
import numpy as np

TOL_MM = 1e-9   # tolerancia por dia (mm); el error de redondeo en float64 es ~1e-13


def residuo_diario(entradas, salidas, S_ini, S_fin):
    """entradas y salidas: listas de arreglos (mm/dia). Devuelve el residuo de cada dia."""
    return (np.sum(entradas, axis=0) - np.sum(salidas, axis=0)
            - (np.asarray(S_fin) - np.asarray(S_ini)))


def resumen(res, tol=TOL_MM):
    """Residuo acumulado, maximo absoluto y si cierra con la tolerancia."""
    res = np.asarray(res)
    return {"acumulado_mm": float(res.sum()), "max_abs_mm": float(np.abs(res).max()),
            "tolerancia_mm": tol, "cierra": bool(np.abs(res).max() <= tol)}

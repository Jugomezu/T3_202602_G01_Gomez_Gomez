"""Arma la tabla diaria de forzantes y caudal observado de la cuenca de San Gil (1998-2022, dia local UTC-5).

Salida: resultados/forzantes/forzantes_cuenca_diaria.csv
  fecha, P_imerg, P_pl, P (= (IMERG + PL)/2, D3), P_chirps (solo contraste), ETp (PM FAO-56, Voronoi), q_obs   [mm/dia]
P_pl y P quedan vacias hasta que se decida el metodo areal de los pluviometros (D-M1a).
Uso: python codigo/04_forzantes_cuenca.py
"""
import pandas as pd

import forzantes as f

SALIDA = f.RAIZ / "resultados/forzantes"
SALIDA.mkdir(parents=True, exist_ok=True)

fechas = pd.date_range("1998-01-01", "2022-12-31", freq="D", name="fecha")
try:
    p_pl = f.p_pluviometros()
except NotImplementedError as e:
    print("aviso:", e)
    p_pl = pd.Series(float("nan"), index=fechas)

tabla = pd.DataFrame({"P_imerg": f.p_imerg(), "P_pl": p_pl, "P_chirps": f.p_chirps(),
                      "ETp": f.etp_cuenca(), "q_obs": f.q_obs_mm()}).reindex(fechas)
tabla.insert(2, "P", (tabla.P_imerg + tabla.P_pl) / 2)
tabla.round(4).to_csv(SALIDA / "forzantes_cuenca_diaria.csv")

A = f.area_cuenca_km2()
anual = tabla.resample("YE").sum(min_count=1).mean()
print(f"area del poligono: {A:.2f} km2 (tabla de la T1: 2098.85)")
print("pesos de Voronoi ETo:", f.pesos_voronoi().round(4).to_dict())
print("dias sin dato:", tabla.isna().sum().to_dict())
print("medias anuales (mm/ano, suma de dias con dato):", anual.round(0).to_dict())

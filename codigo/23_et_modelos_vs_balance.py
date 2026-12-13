"""ET real simulada por cada modelo contra las estimaciones de la seccion 2 (P - q, Budyko-Fu y productos de la T2).

El enunciado (seccion 2) pide comparar despues la ET real de cada modelo con esas estimaciones. Se usan los mismos 14
anos y los mismos dias que el balance anual (D-S2a: anos con a lo sumo 5 % de dias sin Q, solo dias con Q), para que
la comparacion sea con el mismo periodo. Ningun modelo vio estas cifras: es una revision, no una calibracion.

Terminos (seccion 2): ETo = ET de referencia (PM FAO-56, cesped); ETp = demanda que recibe el modelo (aqui ETp = ETo,
sin multiplicador); E = ET real del modelo, limitada por el agua disponible.

Entradas: resultados/balance/balance_anual_por_ano.csv y balance_anual_medio.csv (14_balance_anual.py),
          resultados/m1/m1_v1_diaria.csv, resultados/m2/m2_{V1,KGE,NASH}_diaria.csv (calibraciones)
Salida: resultados/balance/et_modelos_vs_balance.csv
Uso: python codigo/23_et_modelos_vs_balance.py
"""
from pathlib import Path

import pandas as pd

from forzantes import q_obs_mm

RAIZ = Path(__file__).resolve().parents[1]
DIAS_POR_ANO = 365.25            # pasa de media diaria (mm/dia) a lamina anual (mm/ano), igual que en 14

MODELOS = {   # nombre: (archivo, columna de caudal simulado)
    "M1 (V1)": ("resultados/m1/m1_v1_diaria.csv", "q"),
    "M2 (V1, NSE)": ("resultados/m2/m2_V1_diaria.csv", "q"),
    "M2 (KGE)": ("resultados/m2/m2_KGE_diaria.csv", "q"),
    "M2 con Nash": ("resultados/m2/m2_NASH_diaria.csv", "q_t"),
}
# M4 (Andrea Gomez Mahecha, scripts 36 y 39): series agregadas en San Gil; aqui se nombran las columnas de cada modelo.
# M4b con lambda solo se guardo en validacion (2011-2022), asi que se promedia sobre los anos del balance de ese bloque.
MODELOS_M4 = {   # nombre: (archivo, columna de caudal, columna de ET)
    "M4a con Nash": ("resultados/m4/series_agregadas_m2_m4a_m4b.csv", "M4a_NASH_q_total", "M4a_NASH_E"),
    "M4b sin escalar (FC = AWC)": ("resultados/m4/series_agregadas_m2_m4a_m4b.csv", "M4b_V1_q_total", "M4b_V1_E"),
    "M4b con lambda (solo 2011-2022)": ("resultados/f8/series_validacion_2011_2022_f8.csv",
                                        "M4b_lambda_V1_q_total_mm", "M4b_lambda_V1_E_mm"),
}


def main():
    anos_balance = pd.read_csv(RAIZ / "resultados/balance/balance_anual_por_ano.csv").ano.tolist()
    medio = pd.read_csv(RAIZ / "resultados/balance/balance_anual_medio.csv").iloc[0]   # fila de P media

    filas = []
    for nombre, (archivo, col_q) in MODELOS.items():
        sim = pd.read_csv(RAIZ / archivo, parse_dates=["fecha"], index_col="fecha")
        # mismos dias que el balance: anos de D-S2a y solo dias con caudal observado
        dias = sim.index.year.isin(anos_balance) & sim.q_obs.notna()
        e_mm_ano = sim.E[dias].mean() * DIAS_POR_ANO
        q_sim_mm_ano = sim[col_q][dias].mean() * DIAS_POR_ANO
        filas.append({
            "modelo": nombre,
            "ET_real_modelo_mm_ano": round(e_mm_ano, 1),
            "q_sim_mm_ano": round(q_sim_mm_ano, 1),
            "ET_modelo_sobre_ETp": round(e_mm_ano / medio.ETp_mm_ano, 3),
            "dif_vs_P_menos_q_mm": round(e_mm_ano - medio.P_menos_q_mm_ano, 1),
            "dif_vs_budyko_fu_mm": round(e_mm_ano - medio.ET_budyko_fu_mm_ano, 1),
            "dif_vs_productos_T2_mm": round(e_mm_ano - medio.ET_real_productos_T2_mm_ano, 1),
        })
    q_obs = q_obs_mm()
    for nombre, (archivo, col_q, col_e) in MODELOS_M4.items():
        sim = pd.read_csv(RAIZ / archivo, parse_dates=["fecha"], index_col="fecha")
        sim["q_obs"] = q_obs.reindex(sim.index)
        # mismos dias que arriba: anos de D-S2a y solo dias con caudal observado
        dias = sim.index.year.isin(anos_balance) & sim.q_obs.notna()
        e_mm_ano = sim[col_e][dias].mean() * DIAS_POR_ANO
        q_sim_mm_ano = sim[col_q][dias].mean() * DIAS_POR_ANO
        filas.append({
            "modelo": nombre,
            "ET_real_modelo_mm_ano": round(e_mm_ano, 1),
            "q_sim_mm_ano": round(q_sim_mm_ano, 1),
            "ET_modelo_sobre_ETp": round(e_mm_ano / medio.ETp_mm_ano, 3),
            "dif_vs_P_menos_q_mm": round(e_mm_ano - medio.P_menos_q_mm_ano, 1),
            "dif_vs_budyko_fu_mm": round(e_mm_ano - medio.ET_budyko_fu_mm_ano, 1),
            "dif_vs_productos_T2_mm": round(e_mm_ano - medio.ET_real_productos_T2_mm_ano, 1),
        })
    tabla = pd.DataFrame(filas)
    referencia = pd.DataFrame([{
        "modelo": "referencias (seccion 2)", "ET_real_modelo_mm_ano": None, "q_sim_mm_ano": medio.q_mm_ano,
        "ET_modelo_sobre_ETp": None,
        "dif_vs_P_menos_q_mm": medio.P_menos_q_mm_ano, "dif_vs_budyko_fu_mm": medio.ET_budyko_fu_mm_ano,
        "dif_vs_productos_T2_mm": medio.ET_real_productos_T2_mm_ano}])
    salida = pd.concat([tabla, referencia], ignore_index=True)
    salida.to_csv(RAIZ / "resultados/balance/et_modelos_vs_balance.csv", index=False)
    print(salida.to_string(index=False))
    print(f"(fila de referencias: q observado, P - q, Budyko-Fu y productos T2 en mm/ano; ETp = {medio.ETp_mm_ano:.0f})")


if __name__ == "__main__":
    main()

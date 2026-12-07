"""Balance hidrico anual medio de la cuenca del Fonce en San Gil (seccion 2 del enunciado).

Calcula P, q, coeficiente de escorrentia C = q/P y ET residual P - q, y los compara con la ETp (PM FAO-56),
la ET real de productos de la T2 y la curva de Budyko-Fu con el omega de la T2.

Anos que entran (D-S2a, decide Juan): anos calendario con a lo sumo 5 % de dias sin caudal observado.
P, ETp y q se promedian SOLO sobre los dias con Q, para que los vacios de Q no sesguen el balance
(si falta Q en un mes lluvioso, ese mes tampoco cuenta en P).

Entrada: resultados/forzantes/forzantes_cuenca_diaria.csv (codigo/04_forzantes_cuenca.py), datos/tarea2/budyko_resumen.csv
Salidas: resultados/balance/balance_anual_por_ano.csv, resultados/balance/balance_anual_medio.csv
Uso: python codigo/14_balance_anual.py
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "resultados/balance"
SALIDA.mkdir(parents=True, exist_ok=True)

MAX_FRACCION_SIN_Q = 0.05        # D-S2a: un ano cuenta si le faltan a lo sumo 5 % de los dias de Q
DIAS_POR_ANO = 365.25            # pasa de media diaria (mm/dia) a lamina anual (mm/ano)

forzantes = pd.read_csv(RAIZ / "resultados/forzantes/forzantes_cuenca_diaria.csv",
                        parse_dates=["fecha"], index_col="fecha")
budyko_t2 = pd.read_csv(RAIZ / "datos/tarea2/budyko_resumen.csv")
omega_fu = float(budyko_t2.loc[budyko_t2.serie == "P − Q (P̄)", "omega_fu"].iloc[0])           # omega ajustado en la T2
et_real_productos_t2_mm_ano = float(budyko_t2.loc[budyko_t2.serie == "mediana de productos, P = P̄", "ET_mm"].iloc[0])


def et_budyko_fu(p_mm_ano, etp_mm_ano, omega):
    """Curva de Fu (1981): ET/P = 1 + phi - (1 + phi^omega)^(1/omega), con phi = ETp/P (indice de aridez)."""
    phi_aridez = etp_mm_ano / p_mm_ano
    fraccion_evaporada = 1 + phi_aridez - (1 + phi_aridez ** omega) ** (1 / omega)
    return fraccion_evaporada * p_mm_ano


# --- 1. Que anos entran: contar dias sin Q por ano calendario ---
ano = forzantes.index.year
dias_en_ano = forzantes.groupby(ano).size()
dias_sin_q = forzantes.q_obs.isna().groupby(ano).sum()
fraccion_sin_q = dias_sin_q / dias_en_ano
anos_completos = fraccion_sin_q[fraccion_sin_q <= MAX_FRACCION_SIN_Q].index.tolist()

# --- 2. Solo dias con Q dentro de esos anos (P, ETp y q sobre los mismos dias) ---
dias_validos = forzantes[ano.isin(anos_completos) & forzantes.q_obs.notna()]

# --- 3. Tabla por ano (lamina anual = media diaria de los dias con Q x 365.25) ---
por_ano = dias_validos.groupby(dias_validos.index.year)[["P_imerg", "P_pl", "P", "ETp", "q_obs"]].mean() * DIAS_POR_ANO
por_ano["dias_sin_q"] = dias_sin_q.loc[anos_completos]
por_ano["C"] = por_ano.q_obs / por_ano.P                         # coeficiente de escorrentia
por_ano["et_residual_mm"] = por_ano.P - por_ano.q_obs            # P - q: incluye cambio de almacenamiento del ano
por_ano.index.name = "ano"
por_ano.round(3).to_csv(SALIDA / "balance_anual_por_ano.csv")

# --- 4. Balance medio con tres escenarios de lluvia (D3: la diferencia IMERG-PL es incertidumbre) ---
medias = dias_validos[["P_imerg", "P_pl", "P", "ETp", "q_obs"]].mean() * DIAS_POR_ANO
filas = []
for escenario, columna_p in [("P media (IMERG+PL)/2", "P"), ("solo IMERG", "P_imerg"), ("solo pluviometros", "P_pl")]:
    p_mm_ano = medias[columna_p]
    q_mm_ano = medias.q_obs
    etp_mm_ano = medias.ETp
    filas.append({
        "escenario_lluvia": escenario,
        "n_anos": len(anos_completos),
        "P_mm_ano": p_mm_ano,
        "q_mm_ano": q_mm_ano,
        "C": q_mm_ano / p_mm_ano,
        "P_menos_q_mm_ano": p_mm_ano - q_mm_ano,
        "ETp_mm_ano": etp_mm_ano,
        "phi_ETp_sobre_P": etp_mm_ano / p_mm_ano,
        "ET_budyko_fu_mm_ano": et_budyko_fu(p_mm_ano, etp_mm_ano, omega_fu),
        "ET_real_productos_T2_mm_ano": et_real_productos_t2_mm_ano,
        "omega_fu_T2": omega_fu,
    })
medio = pd.DataFrame(filas)
medio.round(3).to_csv(SALIDA / "balance_anual_medio.csv", index=False)

print("anos que entran:", anos_completos)
print(medio.round(3).T.to_string())

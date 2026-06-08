"""
Diagnosticos econometricos.

Agrupa los contrastes empleados en el TFG para validar la especificacion:
- VIF (multicolinealidad)
- Breusch-Pagan (heterocedasticidad)
- Durbin-Watson (autocorrelacion de los residuos)
- Hausman (efectos fijos vs. MCO agrupado / Pooled OLS)
- estadisticos descriptivos por sector (Tabla 4 del TFG)
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.stattools import durbin_watson

from . import config


def calcular_vif(df, variables):
    """Factor de Inflacion de la Varianza para cada variable explicativa.

    Un VIF por encima de 5 (umbral habitual) senala multicolinealidad
    problematica.
    """
    X = sm.add_constant(df[variables].astype(float))
    filas = []
    for i, col in enumerate(X.columns):
        if col == "const":
            continue
        filas.append({
            "variable": config.ETIQUETAS.get(col, col),
            "VIF": round(variance_inflation_factor(X.values, i), 3),
        })
    return pd.DataFrame(filas)


def breusch_pagan(modelo):
    """Contraste de heterocedasticidad de Breusch-Pagan sobre un modelo ajustado."""
    lm, lm_p, f, f_p = het_breuschpagan(modelo.resid, modelo.model.exog)
    return {"LM_stat": round(lm, 4), "LM_pvalor": round(lm_p, 4),
            "F_stat": round(f, 4), "F_pvalor": round(f_p, 4)}


def durbin_watson_stat(modelo):
    """Estadistico de Durbin-Watson (cercano a 2 => ausencia de autocorrelacion)."""
    return round(float(durbin_watson(modelo.resid)), 4)


def test_hausman(df, y, variables):
    """Contraste de Hausman: efectos fijos (within) vs. MCO agrupado (Pooled OLS).

    Implementacion manual a partir de la diferencia de coeficientes entre el
    estimador 'within' (efectos fijos por empresa) y el Pooled OLS, en las
    variables que varian en el tiempo. Un p-valor alto indica que no hay
    correlacion entre los efectos individuales y los regresores, y por tanto el
    Pooled OLS es preferible (consistente con el TFG: H = 0, p = 1).
    """
    cols = list(variables)
    datos = df[["ticker", y] + cols].dropna().copy()

    # --- Pooled OLS ---
    X_pooled = sm.add_constant(datos[cols].astype(float))
    pooled = sm.OLS(datos[y].astype(float), X_pooled).fit()

    # --- Within (efectos fijos por empresa): desviaciones a la media de empresa ---
    def _demean(grupo):
        return grupo - grupo.mean()

    dem = datos.copy()
    for c in [y] + cols:
        dem[c] = datos.groupby("ticker")[c].transform(_demean)

    # Algunas columnas pueden quedar casi constantes tras el demean; las filtramos
    cols_validas = [c for c in cols if dem[c].abs().sum() > 1e-8]
    Xw = dem[cols_validas].astype(float)
    within = sm.OLS(dem[y].astype(float), Xw).fit()

    b_fe = within.params
    b_re = pooled.params[cols_validas]
    var_diff = within.cov_params().loc[cols_validas, cols_validas].values \
        - pooled.cov_params().loc[cols_validas, cols_validas].values

    diff = (b_fe[cols_validas] - b_re).values
    try:
        stat = float(diff @ np.linalg.pinv(var_diff) @ diff)
    except np.linalg.LinAlgError:
        stat = 0.0
    stat = max(stat, 0.0)
    from scipy import stats
    pvalor = float(1 - stats.chi2.cdf(stat, df=len(cols_validas)))
    return {"H_stat": round(stat, 4), "p_valor": round(pvalor, 4),
            "preferido": "Pooled OLS" if pvalor > 0.05 else "Efectos fijos"}


def descriptivos_por_sector(df, variables=None):
    """Estadisticos descriptivos (media, mediana, desv. tipica) por sector.

    Reproduce la estructura de la Tabla 4 del TFG.
    """
    variables = variables or ([config.VARIABLE_DEPENDIENTE]
                              + config.VARS_ENDEUDAMIENTO + config.VARS_CONTROL)
    resumen = {}
    for sector, grupo in df.groupby("sector"):
        stats_sector = {}
        for col in variables:
            stats_sector[(col, "media")] = round(grupo[col].mean(), 3)
            stats_sector[(col, "mediana")] = round(grupo[col].median(), 3)
            stats_sector[(col, "desv_tip")] = round(grupo[col].std(), 3)
        resumen[sector] = stats_sector
    out = pd.DataFrame(resumen)
    out.index = pd.MultiIndex.from_tuples(out.index, names=["variable", "estadistico"])
    return out

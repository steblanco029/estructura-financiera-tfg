"""
Modelos econometricos.

Implementa las estimaciones del TFG:
- Modelo principal: Pooled OLS con errores robustos HC3 y dummies temporales.
- Modelos incrementales V1/V2/V3 para evaluar la contribucion de cada bloque.
- Modelo con termino de interaccion sector x D/E (contraste de H2).
- Regresiones separadas por sector.
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm

from . import config


def _dummies_temporales(df):
    return [c for c in df.columns if c.startswith("anio_")]


def estimar_ols(df, y, regresores, robusto="HC3"):
    """Estima un MCO con errores estandar robustos (HC3 por defecto)."""
    datos = df[[y] + regresores].dropna().astype(float)
    X = sm.add_constant(datos[regresores])
    modelo = sm.OLS(datos[y], X).fit(cov_type=robusto)
    return modelo


def modelo_principal(df):
    """Modelo completo (V3): endeudamiento + control + dummy sector + dummies anio."""
    regresores = (config.VARS_ENDEUDAMIENTO + config.VARS_CONTROL
                  + ["sector_dummy"] + _dummies_temporales(df))
    return estimar_ols(df, config.VARIABLE_DEPENDIENTE, regresores)


def modelos_incrementales(df):
    """Estima V1 (solo endeudamiento), V2 (+control+sector) y V3 (+dummies anio).

    Permite reproducir la progresion del R2 ajustado descrita en el TFG.
    """
    y = config.VARIABLE_DEPENDIENTE
    v1 = estimar_ols(df, y, config.VARS_ENDEUDAMIENTO)
    v2 = estimar_ols(df, y, config.VARS_ENDEUDAMIENTO + config.VARS_CONTROL + ["sector_dummy"])
    v3 = modelo_principal(df)
    return {"V1": v1, "V2": v2, "V3": v3}


def modelo_interaccion(df):
    """Anade el termino de interaccion sector_dummy x D/E (contraste de H2)."""
    out = df.copy()
    out["DE_x_sector"] = out["DE"] * out["sector_dummy"]
    regresores = (config.VARS_ENDEUDAMIENTO + config.VARS_CONTROL
                  + ["sector_dummy", "DE_x_sector"] + _dummies_temporales(out))
    return estimar_ols(out, config.VARIABLE_DEPENDIENTE, regresores)


def modelos_por_sector(df):
    """Regresiones separadas para energia y construccion (sin dummy sectorial)."""
    resultados = {}
    regresores = config.VARS_ENDEUDAMIENTO + config.VARS_CONTROL
    for sector, grupo in df.groupby("sector"):
        resultados[sector] = estimar_ols(grupo, config.VARIABLE_DEPENDIENTE, regresores)
    return resultados


def tabla_coeficientes(modelo, variables=None):
    """Extrae coeficientes, errores robustos, t y p-valor en un DataFrame legible."""
    params = modelo.params
    bse = modelo.bse
    tval = modelo.tvalues
    pval = modelo.pvalues
    idx = variables or list(params.index)
    filas = []
    for v in idx:
        if v not in params.index:
            continue
        p = pval[v]
        sig = "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else "n.s."
        filas.append({
            "variable": config.ETIQUETAS.get(v, v),
            "coeficiente": round(params[v], 4),
            "err_robusto": round(bse[v], 4),
            "t": round(tval[v], 3),
            "p_valor": round(p, 4),
            "signif": sig,
        })
    return pd.DataFrame(filas)


def resumen_ajuste(modelo):
    """R2, R2 ajustado y numero de observaciones."""
    return {"N": int(modelo.nobs), "R2": round(modelo.rsquared, 4),
            "R2_ajustado": round(modelo.rsquared_adj, 4)}

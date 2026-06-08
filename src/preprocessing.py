"""
Preprocesamiento: tratamiento de valores extremos mediante winsorizacion.

Replica el apartado 3.5 del TFG. Se winsorizan UNICAMENTE las variables
explicativas y de control a los percentiles 5 y 95; el TSR (dependiente) se
mantiene intacto para no sesgar los coeficientes estimados.
"""

import pandas as pd

from . import config


def winsorizar_serie(serie, p_inf=config.PCT_INFERIOR, p_sup=config.PCT_SUPERIOR):
    """Recorta los valores de una serie a sus percentiles p_inf y p_sup.

    No elimina observaciones: sustituye los valores por encima/por debajo de los
    umbrales por el propio valor del percentil (clip).
    """
    low = serie.quantile(p_inf)
    high = serie.quantile(p_sup)
    return serie.clip(lower=low, upper=high)


def winsorizar_panel(df, variables=None):
    """Devuelve una copia del panel con las variables indicadas winsorizadas.

    Por defecto winsoriza config.VARS_WINSORIZAR (explicativas + control).
    """
    variables = variables or config.VARS_WINSORIZAR
    out = df.copy()
    for col in variables:
        if col in out.columns:
            out[col] = winsorizar_serie(out[col])
    return out


def comparar_winsorizacion(df_original, df_winsorizado, variables=None):
    """Tabla resumen del efecto de la winsorizacion (min/max antes y despues)."""
    variables = variables or config.VARS_WINSORIZAR
    filas = []
    for col in variables:
        filas.append({
            "variable": config.ETIQUETAS.get(col, col),
            "min_antes": df_original[col].min(),
            "max_antes": df_original[col].max(),
            "min_despues": df_winsorizado[col].min(),
            "max_despues": df_winsorizado[col].max(),
        })
    return pd.DataFrame(filas)

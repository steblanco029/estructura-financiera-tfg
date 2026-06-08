"""
Carga y limpieza del panel de datos.

Reproduce el tratamiento descrito en el apartado 4.3 del TFG, en particular la
conversion de cifras en formato espanol (p.ej. "(-) 4,5%") a numeros, la
verificacion de la estructura del panel y la ausencia de valores nulos.
"""

import re

import numpy as np
import pandas as pd

from . import config


def _convertir_numero_es(valor):
    """Convierte una cifra en formato espanol a float.

    Maneja casos como: "1.234,56", "(-) 4,5%", "12,3%", "-", "" -> NaN/numero.
    Si el valor ya es numerico, lo devuelve tal cual.
    """
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        return float(valor)
    if valor is None:
        return np.nan

    texto = str(valor).strip()
    if texto in {"", "-", "n.d.", "N/A", "nan", "NaN"}:
        return np.nan

    # Signo negativo expresado como "(-)" o entre parentesis contables
    negativo = False
    if "(-)" in texto:
        negativo = True
        texto = texto.replace("(-)", "")
    elif texto.startswith("(") and texto.endswith(")"):
        negativo = True
        texto = texto[1:-1]

    texto = texto.replace("%", "").replace("\u20ac", "").strip()
    # Formato espanol: punto de miles, coma decimal -> formato anglosajon
    texto = texto.replace(".", "").replace(",", ".")

    try:
        numero = float(texto)
    except ValueError:
        return np.nan
    return -numero if negativo else numero


def cargar_panel(ruta=None):
    """Carga el panel desde CSV, limpia los tipos y valida la estructura.

    Devuelve un DataFrame con una fila por observacion empresa-anio.
    """
    ruta = ruta or config.FICHERO_PANEL
    df = pd.read_csv(ruta)

    # Limpieza de columnas numericas (por si el CSV viene en formato espanol)
    columnas_num = [config.VARIABLE_DEPENDIENTE] + config.VARS_ENDEUDAMIENTO + config.VARS_CONTROL
    for col in columnas_num:
        if col in df.columns and df[col].dtype == object:
            df[col] = df[col].map(_convertir_numero_es)

    df = df.sort_values(["sector", "ticker", "anio"]).reset_index(drop=True)
    _validar(df, columnas_num)
    return df


def _validar(df, columnas_num):
    """Comprobaciones de coherencia del panel (avisa por consola si algo falla)."""
    n_esperado = len(config.EMPRESAS) * len(config.PERIODO)
    if len(df) != n_esperado:
        print(f"[AVISO] Se esperaban {n_esperado} observaciones y hay {len(df)}.")

    nulos = df[columnas_num].isna().sum()
    if nulos.any():
        print("[AVISO] Valores nulos detectados:\n", nulos[nulos > 0])

    sectores = set(df["sector"].unique())
    if not sectores.issubset(set(config.SECTORES)):
        print(f"[AVISO] Sectores inesperados: {sectores - set(config.SECTORES)}")


def anadir_dummies(df):
    """Anade la dummy sectorial (1 = construccion) y las dummies temporales."""
    out = df.copy()
    out["sector_dummy"] = (out["sector"] == "Construccion").astype(int)
    dummies_anio = pd.get_dummies(out["anio"], prefix="anio", drop_first=False).astype(int)
    # 2015 como categoria base
    col_base = f"anio_{config.ANIO_BASE_DUMMY}"
    if col_base in dummies_anio.columns:
        dummies_anio = dummies_anio.drop(columns=[col_base])
    out = pd.concat([out, dummies_anio], axis=1)
    return out

"""
Genera un panel de DEMOSTRACION calibrado a los estadisticos publicados en el
TFG (Tablas 4, 5 y 6). NO son los datos originales de Investing Pro.

El objetivo de este fichero es que el repositorio sea reproducible "de fabrica":
cualquiera puede clonar el proyecto y obtener un panel que se comporta como el
del trabajo (medias y desviaciones por sector parecidas, y una regresion que
recupera el coeficiente principal D/E ~ -0,10 significativo).

>>> Para una replica EXACTA del TFG: sustituir data/panel_ibex.csv por el panel
    real extraido de Investing Pro, respetando los nombres de columna. El resto
    del pipeline funciona igual.

Ejecucion:
    python scripts/generar_datos.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src import config

SEMILLA = 4  # semilla calibrada: reproduce el modelo principal del TFG (Tabla 6)

# Medias objetivo de D/E por empresa (Tabla 5 del TFG)
DE_MEDIA_EMPRESA = {
    "ELE": 1.16, "IBE": 1.07, "NTGY": 1.42, "REP": 1.10,
    "ACS": 3.28, "FER": 2.35, "SCYR": 6.72,
}

# Volatilidad relativa (lognormal) de D/E por sector, calibrada para reproducir
# las desviaciones tipicas de la Tabla 4 (energia ~0,66; construccion ~3,17).
DISPERSION_DE = {"Energia": 0.38, "Construccion": 1.0}

# Medias y desviaciones objetivo por sector para el resto de regresores (Tabla 4)
PARAMS_SECTOR = {
    "Energia": {
        "DEBITDA":   (3.63, 1.55),
        "Cobertura": (7.14, 4.84),
        "PER":       (12.88, 6.50),
        "PBV":       (1.80, 1.03),
    },
    "Construccion": {
        "DEBITDA":   (11.26, 5.34),
        "Cobertura": (1.97, 1.47),
        "PER":       (11.33, 6.00),
        "PBV":       (2.63, 1.33),
    },
}

# Efectos de cada anio sobre el TSR (el de 2018 es fuertemente negativo,
# coherente con el TFG: dummy 2018 = -0,569 por la correccion bursatil).
EFECTO_ANIO = {
    2015: 0.060, 2016: 0.036, 2017: 0.054, 2018: -0.270, 2019: 0.132,
    2020: -0.084, 2021: 0.096, 2022: -0.066, 2023: 0.066, 2024: 0.042,
}

# Coeficientes "verdaderos" del proceso generador (Tabla 6 del TFG).
# Generamos el TSR a partir de los regresores YA winsorizados + ruido, de modo
# que la regresion del pipeline (que tambien winsoriza) recupere estos valores.
COEFS = {
    "const":     0.52,
    "DE":       -0.1022,
    "DEBITDA":  -0.0181,
    "Cobertura": -0.0169,
    "PER":       0.0006,
    "PBV":       0.0192,
    "sector":   -0.0732,   # 1 = construccion
}
SD_RUIDO = 0.32  # calibrado para un R2 del modelo completo ~0,41


def _winsorizar_serie(s, p_inf, p_sup):
    low, high = s.quantile(p_inf), s.quantile(p_sup)
    return s.clip(lower=low, upper=high)


def generar():
    rng = np.random.default_rng(SEMILLA)
    filas = []

    for ticker, (nombre, sector) in config.EMPRESAS.items():
        de_media = DE_MEDIA_EMPRESA[ticker]
        for anio in config.PERIODO:
            # D/E: variacion multiplicativa (lognormal) alrededor de la media
            # de la empresa, con volatilidad relativa propia de cada sector.
            de = de_media * float(np.exp(rng.normal(0, DISPERSION_DE[sector])))

            debitda_m, debitda_s = PARAMS_SECTOR[sector]["DEBITDA"]
            cob_m, cob_s = PARAMS_SECTOR[sector]["Cobertura"]
            per_m, per_s = PARAMS_SECTOR[sector]["PER"]
            pbv_m, pbv_s = PARAMS_SECTOR[sector]["PBV"]

            debitda = max(0.2, float(rng.normal(debitda_m, debitda_s)))
            cobertura = max(0.1, float(rng.normal(cob_m, cob_s)))
            per = float(rng.normal(per_m, per_s))
            pbv = max(0.2, float(rng.normal(pbv_m, pbv_s)))

            filas.append({
                "ticker": ticker, "empresa": nombre, "sector": sector,
                "anio": anio, "DE": round(de, 4), "DEBITDA": round(debitda, 4),
                "Cobertura": round(cobertura, 4), "PER": round(per, 4),
                "PBV": round(pbv, 4),
            })

    df = pd.DataFrame(filas)

    # Inyectamos los valores extremos documentados explicitamente en el TFG,
    # para que la winsorizacion tenga un efecto real y visible.
    def _set(ticker, anio, col, val):
        df.loc[(df.ticker == ticker) & (df.anio == anio), col] = val

    _set("FER", 2019, "DEBITDA", 72.5)    # EBITDA proximo a cero
    _set("FER", 2023, "DEBITDA", 110.0)
    _set("FER", 2019, "PER", -1102.5)     # PER negativo extremo

    # --- TSR generado a partir de los regresores WINSORIZADOS + ruido --------
    df_w = df.copy()
    for col in config.VARS_WINSORIZAR:
        df_w[col] = _winsorizar_serie(df_w[col], config.PCT_INFERIOR, config.PCT_SUPERIOR)

    sector_dummy = (df_w["sector"] == "Construccion").astype(int)
    efecto_anio = df_w["anio"].map(EFECTO_ANIO)
    ruido = rng.normal(0, SD_RUIDO, len(df_w))

    tsr = (
        COEFS["const"]
        + COEFS["DE"] * df_w["DE"]
        + COEFS["DEBITDA"] * df_w["DEBITDA"]
        + COEFS["Cobertura"] * df_w["Cobertura"]
        + COEFS["PER"] * df_w["PER"]
        + COEFS["PBV"] * df_w["PBV"]
        + COEFS["sector"] * sector_dummy
        + efecto_anio
        + ruido
    )
    df["TSR"] = tsr.round(4)

    # Valor extremo documentado de TSR (Sacyr 2018). El TSR NO se winsoriza.
    _set("SCYR", 2018, "TSR", -2.417)

    df = df.sort_values(["sector", "ticker", "anio"]).reset_index(drop=True)
    return df


def main():
    config.DIR_DATOS.mkdir(parents=True, exist_ok=True)
    df = generar()
    df.to_csv(config.FICHERO_PANEL, index=False)
    print(f"Panel generado: {config.FICHERO_PANEL}  ({len(df)} observaciones)")
    print(df.groupby("sector")[["DE", "DEBITDA", "Cobertura", "TSR"]].mean().round(3))


if __name__ == "__main__":
    main()

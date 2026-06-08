"""
Configuración central del proyecto.

Aquí se centralizan los parámetros que usa todo el análisis: empresas de la
muestra, sectores, periodo temporal, variables del modelo y rutas de salida.
Tener esto en un único sitio evita "números mágicos" repartidos por el código.
"""

from pathlib import Path

# --------------------------------------------------------------------------- #
# Rutas del proyecto
# --------------------------------------------------------------------------- #
RAIZ = Path(__file__).resolve().parent.parent
DIR_DATOS = RAIZ / "data"
DIR_SALIDA = RAIZ / "outputs"
DIR_FIGURAS = DIR_SALIDA / "figures"
DIR_TABLAS = DIR_SALIDA / "tables"

FICHERO_PANEL = DIR_DATOS / "panel_ibex.csv"

# --------------------------------------------------------------------------- #
# Muestra: 7 empresas del IBEX 35, 2015-2024 (70 observaciones empresa-año)
# --------------------------------------------------------------------------- #
PERIODO = list(range(2015, 2025))  # 2015..2024
ANIO_BASE_DUMMY = 2015             # año de referencia para las dummies temporales

# ticker -> (nombre, sector)
EMPRESAS = {
    "ELE":  ("Endesa, S.A.",                      "Energia"),
    "IBE":  ("Iberdrola, S.A.",                   "Energia"),
    "NTGY": ("Naturgy Energy Group, S.A.",        "Energia"),
    "REP":  ("Repsol, S.A.",                      "Energia"),
    "ACS":  ("ACS, Actividades de Construccion",  "Construccion"),
    "FER":  ("Ferrovial, S.E.",                   "Construccion"),
    "SCYR": ("Sacyr, S.A.",                        "Construccion"),
}

SECTORES = ("Energia", "Construccion")

# --------------------------------------------------------------------------- #
# Variables del modelo
# --------------------------------------------------------------------------- #
VARIABLE_DEPENDIENTE = "TSR"

# Variables explicativas de endeudamiento
VARS_ENDEUDAMIENTO = ["DE", "DEBITDA", "Cobertura"]

# Variables de control de valoración
VARS_CONTROL = ["PER", "PBV"]

# Variables que se winsorizan (explicativas y control; NUNCA el TSR).
# Es la decisión metodológica del TFG: winsorizar la dependiente sesgaría
# los coeficientes estimados.
VARS_WINSORIZAR = VARS_ENDEUDAMIENTO + VARS_CONTROL

# Percentiles de winsorización
PCT_INFERIOR = 0.05
PCT_SUPERIOR = 0.95

# Signo económico esperado de cada coeficiente (para el resumen de hipótesis)
SIGNO_ESPERADO = {
    "DE":        "negativo",   # H1a: mayor apalancamiento -> menor TSR
    "DEBITDA":   "negativo",   # H1b
    "Cobertura": "positivo",   # H1c: mayor capacidad de pago -> mayor TSR
}

# Nombres "bonitos" para tablas y gráficos
ETIQUETAS = {
    "TSR":        "TSR",
    "DE":         "Deuda / Patrimonio (D/E)",
    "DEBITDA":    "Deuda Total / EBITDA",
    "Cobertura":  "Cobertura de intereses",
    "PER":        "PER",
    "PBV":        "Price-to-Book",
    "sector_dummy": "Dummy sector (construccion)",
}

"""
Visualizaciones del analisis.

Genera las figuras principales en formato PNG dentro de outputs/figures.
Estilo sobrio y homogeneo, pensado para incluirse en el README o en un informe.
"""

import matplotlib
matplotlib.use("Agg")  # backend sin ventana (para entornos sin pantalla)
import matplotlib.pyplot as plt
import numpy as np

from . import config

# Paleta sectorial coherente en todas las figuras
COLOR = {"Energia": "#2c6e9c", "Construccion": "#c0552b"}
plt.rcParams.update({
    "figure.dpi": 130,
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
})


def _guardar(fig, nombre):
    config.DIR_FIGURAS.mkdir(parents=True, exist_ok=True)
    ruta = config.DIR_FIGURAS / nombre
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
    return ruta


def evolucion_endeudamiento(df):
    """Evolucion de la D/E media anual por sector (2015-2024)."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for sector in config.SECTORES:
        sub = (df[df.sector == sector].groupby("anio")["DE"].mean())
        ax.plot(sub.index, sub.values, marker="o", label=sector, color=COLOR[sector], lw=2)
    ax.set_title("Evolucion de la ratio Deuda/Patrimonio media por sector")
    ax.set_xlabel("Anio"); ax.set_ylabel("D/E media")
    ax.legend(frameon=False)
    return _guardar(fig, "01_evolucion_endeudamiento.png")


def dispersion_de_tsr(df):
    """Diagrama de dispersion D/E vs TSR con recta de regresion por sector."""
    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    for sector in config.SECTORES:
        sub = df[df.sector == sector]
        ax.scatter(sub["DE"], sub["TSR"], color=COLOR[sector], alpha=0.7,
                   edgecolor="white", s=55, label=sector)
        if len(sub) > 2:
            b, a = np.polyfit(sub["DE"], sub["TSR"], 1)
            xs = np.linspace(sub["DE"].min(), sub["DE"].max(), 50)
            ax.plot(xs, a + b * xs, color=COLOR[sector], lw=2, ls="--")
    ax.axhline(0, color="gray", lw=0.8)
    ax.set_title("Relacion entre apalancamiento (D/E) y rentabilidad (TSR)")
    ax.set_xlabel("Deuda / Patrimonio (D/E)"); ax.set_ylabel("TSR")
    ax.legend(frameon=False)
    return _guardar(fig, "02_dispersion_de_tsr.png")


def cajas_tsr(df):
    """Boxplot del TSR por sector."""
    fig, ax = plt.subplots(figsize=(6.5, 4.8))
    datos = [df[df.sector == s]["TSR"].values for s in config.SECTORES]
    bp = ax.boxplot(datos, tick_labels=list(config.SECTORES), patch_artist=True,
                    medianprops=dict(color="black"))
    for parche, sector in zip(bp["boxes"], config.SECTORES):
        parche.set_facecolor(COLOR[sector]); parche.set_alpha(0.6)
    ax.axhline(0, color="gray", lw=0.8, ls=":")
    ax.set_title("Distribucion del TSR por sector (2015-2024)")
    ax.set_ylabel("TSR")
    return _guardar(fig, "03_cajas_tsr.png")


def coeficientes_modelo(modelo):
    """Grafico tipo 'forest plot' de los coeficientes del modelo principal."""
    variables = config.VARS_ENDEUDAMIENTO + config.VARS_CONTROL + ["sector_dummy"]
    coefs = [modelo.params[v] for v in variables]
    errs = [1.96 * modelo.bse[v] for v in variables]
    etiquetas = [config.ETIQUETAS.get(v, v) for v in variables]
    colores = ["#1b7837" if (c - e > 0 or c + e < 0) else "#999999"
               for c, e in zip(coefs, errs)]

    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    y = np.arange(len(variables))
    ax.errorbar(coefs, y, xerr=errs, fmt="o", color="black",
                ecolor="gray", capsize=4, zorder=3)
    for yi, c, col in zip(y, coefs, colores):
        ax.scatter(c, yi, color=col, s=70, zorder=4)
    ax.axvline(0, color="red", lw=1, ls="--")
    ax.set_yticks(y); ax.set_yticklabels(etiquetas)
    ax.invert_yaxis()
    ax.set_title("Coeficientes del modelo principal (IC 95%, errores HC3)")
    ax.set_xlabel("Coeficiente sobre el TSR")
    return _guardar(fig, "04_coeficientes_modelo.png")


def comparativa_sectorial(modelos_sector):
    """Compara el coeficiente de D/E estimado por separado en cada sector."""
    sectores = list(modelos_sector.keys())
    coefs = [modelos_sector[s].params["DE"] for s in sectores]
    errs = [1.96 * modelos_sector[s].bse["DE"] for s in sectores]
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    barras = ax.bar(sectores, coefs, yerr=errs, capsize=6,
                    color=[COLOR[s] for s in sectores], alpha=0.8)
    ax.axhline(0, color="gray", lw=0.8)
    ax.set_title("Efecto de D/E sobre el TSR por sector (regresiones separadas)")
    ax.set_ylabel("Coeficiente de D/E")
    for b, c in zip(barras, coefs):
        ax.text(b.get_x() + b.get_width() / 2, c, f"{c:.3f}",
                ha="center", va="bottom" if c >= 0 else "top")
    return _guardar(fig, "05_comparativa_sectorial.png")


def generar_todas(df, modelo_principal, modelos_sector):
    """Genera todas las figuras y devuelve la lista de rutas creadas."""
    return [
        evolucion_endeudamiento(df),
        dispersion_de_tsr(df),
        cajas_tsr(df),
        coeficientes_modelo(modelo_principal),
        comparativa_sectorial(modelos_sector),
    ]

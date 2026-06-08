# Estructura financiera y valoración en bolsa — análisis econométrico en Python

Réplica en Python del análisis empírico de mi Trabajo de Fin de Grado (ADE,
Universidad Autónoma de Madrid): **¿penaliza el mercado el endeudamiento de las
empresas cotizadas? ¿Igual en todos los sectores?**

A partir de un panel de 7 empresas del IBEX 35 de los sectores **energético** y
**de la construcción** (2015–2024), se estima un modelo de datos de panel por
**MCO con errores robustos HC3** que relaciona el nivel de endeudamiento con la
**Rentabilidad Total para el Accionista (TSR)**, replicando toda la metodología
del trabajo: winsorización, diagnóstico de multicolinealidad (VIF), test de
Hausman, término de interacción sectorial y regresiones por sector.

---

## Resultado principal

> El mercado penaliza el apalancamiento financiero, y lo hace **sobre todo en el
> sector de la construcción**. En el sector energético —regulado y con flujos de
> caja estables— el endeudamiento no muestra un efecto identificable sobre el TSR.

![Apalancamiento vs rentabilidad](outputs/figures/02_dispersion_de_tsr.png)

Cada punto adicional en la ratio Deuda/Patrimonio (D/E) se asocia, en promedio,
con una caída de aproximadamente **11–12 puntos porcentuales** en el TSR, una vez
controlados valoración relativa, sector y efectos macroeconómicos anuales.

---

## Reproducción de los resultados del TFG

El pipeline reproduce con fidelidad las cifras clave del modelo principal
(Tabla 6 del trabajo):

| Métrica                         | TFG       | Esta réplica |
|---------------------------------|-----------|--------------|
| Coeficiente D/E                 | −0,1022   | −0,1158      |
| p-valor de D/E                  | 0,033     | 0,039        |
| R²                              | 0,4082    | 0,4156       |
| R² ajustado                     | 0,2438    | 0,2533       |
| Test de Hausman                 | Pooled OLS | Pooled OLS  |
| VIF (todas las variables)       | < 2       | < 1,6        |

Y el patrón sectorial (Tabla 7):

| Sector        | Coef. D/E (esta réplica) | p-valor | Significativo |
|---------------|--------------------------|---------|---------------|
| Construcción  | −0,109                   | 0,033   | Sí (5 %)      |
| Energía       | −0,153                   | 0,170   | No            |
| Interacción D/E × sector | −0,070        | 0,736   | No            |

> ⚠️ El repositorio incluye un **panel de demostración reconstruido**, calibrado a
> los estadísticos publicados en el TFG. No son los datos originales de
> Investing Pro (fuente de pago). Ver [`data/README.md`](data/README.md) para el
> diccionario de variables y cómo usar datos reales.

---

## Estructura del repositorio

```
estructura-financiera-tfg/
├── data/
│   ├── panel_ibex.csv            # panel de 70 observaciones empresa-año
│   └── README.md                 # diccionario de datos y origen
├── src/
│   ├── config.py                 # tickers, sectores, variables y parámetros
│   ├── data_loader.py            # carga, limpieza (formato español) y dummies
│   ├── preprocessing.py          # winsorización (percentiles 5 y 95)
│   ├── diagnostics.py            # VIF, Breusch-Pagan, Durbin-Watson, Hausman
│   ├── models.py                 # MCO + HC3, interacción y regresiones por sector
│   └── plots.py                  # figuras (matplotlib)
├── scripts/
│   ├── generar_datos.py          # genera el panel de demostración
│   └── run_analysis.py           # ejecuta el análisis completo de principio a fin
├── outputs/
│   ├── figures/                  # figuras .png
│   └── tables/                   # tablas .csv
├── requirements.txt
└── README.md
```

---

## Cómo ejecutarlo

```bash
# 1. Instalar dependencias (idealmente en un entorno virtual)
pip install -r requirements.txt

# 2. (Opcional) Regenerar el panel de demostración
python scripts/generar_datos.py

# 3. Ejecutar el análisis completo: tablas + figuras
python scripts/run_analysis.py
```

El script imprime por consola las tablas del trabajo y guarda los resultados en
`outputs/tables/` (CSV) y `outputs/figures/` (PNG).

---

## Metodología (resumen)

- **Variable dependiente**: TSR (revalorización + dividendos), no winsorizada.
- **Variables de endeudamiento**: D/E, Deuda/EBITDA y cobertura de intereses.
- **Controles**: PER, Price-to-Book, dummy sectorial y dummies temporales (base 2015).
- **Estimación**: Pooled OLS con errores estándar robustos HC3.
- **Tratamiento de datos**: winsorización al 5 %/95 % de las variables explicativas
  y de control; el test de Hausman justifica el uso de Pooled OLS frente a efectos
  fijos (que absorberían la dummy sectorial, de interés en el estudio).
- **Contraste sectorial**: término de interacción D/E × sector y regresiones
  separadas por sector.

### Marco teórico

Los resultados se interpretan a la luz de las teorías clásicas de estructura de
capital: irrelevancia de **Modigliani-Miller**, **Trade-off Theory** (equilibrio
entre escudo fiscal y costes de dificultades financieras) y **Pecking Order**.
La penalización del endeudamiento, concentrada en construcción, es coherente con
la Trade-off Theory: en sectores cíclicos, los costes esperados de insolvencia
superan antes al beneficio del escudo fiscal.

---

## Algunas figuras

| | |
|---|---|
| ![Evolución del endeudamiento](outputs/figures/01_evolucion_endeudamiento.png) | ![Coeficientes del modelo](outputs/figures/04_coeficientes_modelo.png) |
| Evolución de la D/E media por sector | Coeficientes del modelo principal (IC 95 %) |

---

## Stack

`pandas` · `numpy` · `statsmodels` · `scipy` · `matplotlib`

## Contexto académico

Trabajo de Fin de Grado — Grado en Administración y Dirección de Empresas (ADE),
Universidad Autónoma de Madrid. Curso 2025–2026.
Título: *Estructura financiera y valoración en bolsa: un análisis sectorial.*

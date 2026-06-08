# Datos

## `panel_ibex.csv`

Panel de datos con **70 observaciones empresa-año** (7 empresas × 10 años,
2015–2024). Una fila por empresa y ejercicio.

| Columna     | Descripción                                                        | Unidad        |
|-------------|--------------------------------------------------------------------|---------------|
| `ticker`    | Código bursátil de la empresa (ELE, IBE, NTGY, REP, ACS, FER, SCYR)| —             |
| `empresa`   | Razón social                                                        | —             |
| `sector`    | `Energia` o `Construccion`                                          | categórica    |
| `anio`      | Ejercicio (2015–2024)                                               | año           |
| `TSR`       | Rentabilidad Total para el Accionista — **variable dependiente**    | tanto por uno |
| `DE`        | Deuda / Patrimonio Neto (Debt-to-Equity)                            | ratio (veces) |
| `DEBITDA`   | Deuda Total / EBITDA                                                | ratio (veces) |
| `Cobertura` | Cobertura de intereses (EBIT / Gastos financieros)                 | ratio (veces) |
| `PER`       | Price-to-Earnings Ratio — variable de control                      | ratio (veces) |
| `PBV`       | Price-to-Book — variable de control                                | ratio (veces) |

El `TSR` se expresa en tanto por uno (p.ej. `0.10` = +10 %).

## Origen del fichero (importante)

> Este CSV es un **panel de demostración reconstruido**, calibrado a los
> estadísticos publicados en el TFG (Tablas 4, 5 y 6): medias y desviaciones
> típicas por sector, y un modelo que recupera el coeficiente principal
> D/E ≈ −0,10 significativo al 5 %. **No** son los datos originales de
> Investing Pro (fuente de pago utilizada en el trabajo).
>
> El objetivo es que el repositorio sea reproducible "de fábrica" sin depender
> de una licencia. Se genera de forma determinista con:
>
> ```bash
> python scripts/generar_datos.py
> ```

## Cómo usar los datos reales

Para una réplica exacta del TFG, sustituye `panel_ibex.csv` por el panel real
respetando **los mismos nombres de columna**. El resto del pipeline
(`scripts/run_analysis.py`) funciona sin cambios. El cargador
(`src/data_loader.py`) ya contempla cifras en formato español (p.ej. `"(-) 4,5%"`).

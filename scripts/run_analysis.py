"""
Pipeline completo del analisis empirico.

Reproduce, paso a paso, el analisis del TFG:
  1. Carga y limpieza del panel.
  2. Estadisticos descriptivos por sector (Tabla 4).
  3. Winsorizacion de explicativas/control (apartado 3.5).
  4. Diagnostico de multicolinealidad (VIF, Tabla 3).
  5. Modelo principal MCO + HC3 con dummies temporales (Tabla 6).
  6. Modelos incrementales V1/V2/V3.
  7. Contraste de diferencias sectoriales: interaccion + regresiones por sector (Tabla 7).
  8. Diagnosticos del modelo (Breusch-Pagan, Durbin-Watson, Hausman).
  9. Figuras y exportacion de tablas.

Ejecucion:
    python scripts/run_analysis.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src import config, data_loader, preprocessing, diagnostics, models, plots


def _titulo(texto):
    print("\n" + "=" * 70)
    print(texto)
    print("=" * 70)


def _guardar_tabla(df, nombre):
    config.DIR_TABLAS.mkdir(parents=True, exist_ok=True)
    ruta = config.DIR_TABLAS / nombre
    df.to_csv(ruta)
    return ruta


def main():
    # 1. Carga --------------------------------------------------------------
    _titulo("1. CARGA Y LIMPIEZA DEL PANEL")
    df_raw = data_loader.cargar_panel()
    print(f"Observaciones: {len(df_raw)}  |  Empresas: {df_raw['ticker'].nunique()}"
          f"  |  Periodo: {df_raw['anio'].min()}-{df_raw['anio'].max()}")

    # 2. Descriptivos (datos brutos, solo informativo) ----------------------
    # 3. Winsorizacion ------------------------------------------------------
    _titulo("2-3. WINSORIZACION (percentiles 5 y 95; el TSR no se winsoriza)")
    df_w = preprocessing.winsorizar_panel(df_raw)
    comp = preprocessing.comparar_winsorizacion(df_raw, df_w)
    print(comp.to_string(index=False))
    _guardar_tabla(comp, "winsorizacion_efecto.csv")

    df_w = data_loader.anadir_dummies(df_w)

    # Tabla 4: descriptivos por sector (datos winsorizados)
    _titulo("TABLA 4. ESTADISTICOS DESCRIPTIVOS POR SECTOR (winsorizados)")
    desc = diagnostics.descriptivos_por_sector(df_w)
    print(desc.to_string())
    _guardar_tabla(desc, "tabla4_descriptivos_sector.csv")

    # 4. Multicolinealidad --------------------------------------------------
    _titulo("TABLA 3. DIAGNOSTICO DE MULTICOLINEALIDAD (VIF)")
    vif = diagnostics.calcular_vif(df_w, config.VARS_ENDEUDAMIENTO + config.VARS_CONTROL)
    print(vif.to_string(index=False))
    print("Umbral critico de referencia: VIF > 5")
    _guardar_tabla(vif, "tabla3_vif.csv")

    # 5. Modelo principal ---------------------------------------------------
    _titulo("TABLA 6. MODELO PRINCIPAL (MCO con errores robustos HC3)")
    m = models.modelo_principal(df_w)
    tabla6 = models.tabla_coeficientes(
        m, config.VARS_ENDEUDAMIENTO + config.VARS_CONTROL + ["sector_dummy"])
    print(tabla6.to_string(index=False))
    print(models.resumen_ajuste(m))
    _guardar_tabla(tabla6, "tabla6_modelo_principal.csv")

    # 6. Modelos incrementales ---------------------------------------------
    _titulo("MODELOS INCREMENTALES (R2 ajustado por bloques)")
    inc = models.modelos_incrementales(df_w)
    for k, v in inc.items():
        r = models.resumen_ajuste(v)
        print(f"  {k}: R2={r['R2']:.4f}  R2_ajustado={r['R2_ajustado']:.4f}")

    # 7. Diferencias sectoriales -------------------------------------------
    _titulo("TABLA 7. DIFERENCIAS SECTORIALES")
    mi = models.modelo_interaccion(df_w)
    print(f"Termino de interaccion D/E x sector: "
          f"coef={mi.params['DE_x_sector']:.4f}  p={mi.pvalues['DE_x_sector']:.4f}")
    sec = models.modelos_por_sector(df_w)
    filas = []
    for sector, mod in sec.items():
        r = models.resumen_ajuste(mod)
        filas.append({
            "sector": sector,
            "coef_DE": round(mod.params["DE"], 4),
            "p_DE": round(mod.pvalues["DE"], 4),
            "R2": r["R2"], "R2_ajustado": r["R2_ajustado"], "N": r["N"],
        })
    tabla7 = pd.DataFrame(filas)
    print(tabla7.to_string(index=False))
    _guardar_tabla(tabla7, "tabla7_sectorial.csv")

    # 8. Diagnosticos del modelo -------------------------------------------
    _titulo("DIAGNOSTICOS DEL MODELO PRINCIPAL")
    bp = diagnostics.breusch_pagan(m)
    dw = diagnostics.durbin_watson_stat(m)
    haus = diagnostics.test_hausman(
        df_w, config.VARIABLE_DEPENDIENTE,
        config.VARS_ENDEUDAMIENTO + config.VARS_CONTROL)
    print(f"Breusch-Pagan (heterocedasticidad): LM p-valor = {bp['LM_pvalor']}")
    print(f"Durbin-Watson (autocorrelacion):    {dw}  (ideal ~ 2)")
    print(f"Hausman (EF vs Pooled OLS):          H = {haus['H_stat']}, "
          f"p = {haus['p_valor']}  =>  {haus['preferido']}")

    # 9. Figuras ------------------------------------------------------------
    _titulo("9. GENERACION DE FIGURAS")
    rutas = plots.generar_todas(df_w, m, sec)
    for r in rutas:
        print(f"  figura: {r.relative_to(config.RAIZ)}")

    # Contraste de hipotesis (resumen final) --------------------------------
    _titulo("CONTRASTE DE HIPOTESIS")
    coef_de = m.params["DE"]; p_de = m.pvalues["DE"]
    h1a = "CONFIRMADA" if (coef_de < 0 and p_de < 0.05) else "NO confirmada"
    print(f"H1a (D/E negativo y significativo): {h1a} "
          f"(coef={coef_de:.4f}, p={p_de:.4f})")
    print(f"H2  (interaccion sectorial significativa): "
          f"{'CONFIRMADA' if mi.pvalues['DE_x_sector'] < 0.05 else 'NO confirmada formalmente'} "
          f"(p={mi.pvalues['DE_x_sector']:.4f}); no obstante, el efecto se concentra en "
          f"construccion (regresiones separadas).")

    _titulo("ANALISIS COMPLETADO")
    print(f"Tablas en:  {config.DIR_TABLAS.relative_to(config.RAIZ)}")
    print(f"Figuras en: {config.DIR_FIGURAS.relative_to(config.RAIZ)}")


if __name__ == "__main__":
    main()

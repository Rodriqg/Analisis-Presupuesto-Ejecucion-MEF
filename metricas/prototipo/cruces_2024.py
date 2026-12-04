"""Agrega a datos/municipios_2024.csv las columnas que necesitan las métricas combinadas.

Uso (desde la raíz del proyecto):  .venv/bin/python metricas/prototipo/cruces_2024.py

Es un paso del prototipo, no del pipeline: lee Silver (SIAF) y Bronze (RENAMU 2025 y ESAT del
SISMEPRE) como dato preliminar. Cuando existan Gold y el Silver del SISMEPRE, estas columnas deben
salir de ahí. Se puede ejecutar varias veces: reemplaza las columnas que agrega.
"""
from pathlib import Path

import duckdb
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
DESTINO = RAIZ / "metricas/prototipo/datos/municipios_2024.csv"
SIAF = RAIZ / "data/silver/siaf_ingreso/**/*.parquet"
RENAMU = RAIZ / "data/bronze/renamu/2025/2025_F01_municipalidades/984-Modulo1963/Base-Datos_2025_f_.csv"
SISMEPRE = RAIZ / "data/bronze/sismepre_predial"
ANIO = 2024  # año del dato (RENAMU edición 2025, ESAT de la aplicación 2024)

# --- SIAF (Silver): arbitrios y licencia de construcción, por municipalidad -------------------
siaf = duckdb.sql(f"""
    select ubigeo,
      sum(monto_recaudado) filter (where especifica_det_nombre = 'SERENAZGO')                 as arb_serenazgo,
      sum(monto_recaudado) filter (where especifica_det_nombre = 'LIMPIEZA PUBLICA')          as arb_limpieza,
      sum(monto_recaudado) filter (where especifica_det_nombre = 'LICENCIA DE CONSTRUCCION')  as lic_construccion
    from read_parquet('{SIAF}', hive_partitioning = 1)
    where anio = {ANIO}
    group by ubigeo
""").df()

# --- RENAMU 2025 (Bronze): área de ejecución coactiva y licencias de edificación otorgadas -----
lic = [f"P35A_{i}" for i in range(1, 12)]
r = pd.read_csv(RENAMU, sep=";", encoding="utf-8-sig", dtype=str, usecols=["Ubigeo", "P33A", *lic])
renamu = pd.DataFrame({
    "ubigeo": r["Ubigeo"].str.zfill(6),
    # P33A: 1 = sí y depende de rentas · 2 = sí y no depende · 3 = no tiene
    "area_coactiva": pd.to_numeric(r["P33A"], errors="coerce").map({1: 1, 2: 1, 3: 0}),
    "licencias_edificacion": r[lic].apply(pd.to_numeric, errors="coerce").sum(axis=1, min_count=1),
})

# --- SISMEPRE, ESAT (Bronze): emisión, recaudación, saldo y predios del año -------------------
# El número de formulario cambia de significado según el año de aplicación: se identifica por la
# abreviatura (3A emisión inicial, 3B recaudación mensual, 3C saldos por cobrar).
form = pd.read_csv(SISMEPRE / "rentas_formulario.csv", dtype=str)[["ANO_APLICACION", "FORMULARIO_ID", "ABREVIATURA"]].drop_duplicates()
e = pd.read_csv(SISMEPRE / "rentas_esat_estadistica_atm.csv", dtype=str).merge(form, on=["ANO_APLICACION", "FORMULARIO_ID"], how="left")
e = e[(e["ANO_APLICACION"] == str(ANIO)) & (e["ANO_ESTADISTICA"] == str(ANIO))]
n = lambda d, c: pd.to_numeric(d[c], errors="coerce").fillna(0)
a = e[e["ABREVIATURA"] == "3A"]
b = e[e["ABREVIATURA"] == "3B"]
c = e[(e["ABREVIATURA"] == "3C") & (e["PERIODO"] == "2")]  # saldo al cierre del año
esat = (
    pd.DataFrame({"ubigeo": a["UBIGEO"], "esat_emision": n(a, "MON_EMISIONPREDIAL_AFECTO"), "esat_predios": n(a, "NUM_EMISIONPREDIAL_AFECTO")})
    .merge(b.assign(v=n(b, "MON_RECAUDACTUAL_ORDIN") + n(b, "MON_RECAUDACTUAL_COAC"), coac=n(b, "MON_RECAUDACTUAL_COAC"))
           .groupby("UBIGEO", as_index=False)[["v", "coac"]].sum()
           .rename(columns={"UBIGEO": "ubigeo", "v": "esat_recaudacion", "coac": "esat_recaudacion_coactiva"}), on="ubigeo", how="outer")
    .merge(pd.DataFrame({"ubigeo": c["UBIGEO"], "esat_saldo": n(c, "MON_SALDOPREDIAL_ORD") + n(c, "MON_SALDOPREDIAL_COAC")}), on="ubigeo", how="outer")
)

# --- Unir a la tabla del prototipo ------------------------------------------------------------
m = pd.read_csv(DESTINO, dtype=str)
nuevas = [*siaf.columns[1:], *renamu.columns[1:], *esat.columns[1:]]
m = m.drop(columns=[x for x in nuevas if x in m.columns])
filas = len(m)
m = m.merge(siaf, on="ubigeo", how="left").merge(renamu, on="ubigeo", how="left").merge(esat, on="ubigeo", how="left")
assert len(m) == filas, "el cruce duplicó municipalidades"
for x in nuevas:
    m[x] = pd.to_numeric(m[x], errors="coerce").round(2)
m.to_csv(DESTINO, index=False)

print(f"{DESTINO.relative_to(RAIZ)}: {len(m)} municipalidades")
for x in nuevas:
    print(f"  {x:28s} con dato: {m[x].notna().sum():5d}   suma: {m[x].sum():,.0f}")

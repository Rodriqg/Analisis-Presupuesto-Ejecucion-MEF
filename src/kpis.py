"""Motor de KPIs: la base municipalidad × año y el cálculo de un KPI de data/gold/kpis.yaml.

Lo usan el notebook 07_gold_kpis (escribe fact_kpi) y la app de Streamlit (calcula
con los filtros del usuario). Así hay una sola definición de cada KPI.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

CONCEPTOS = ["ingreso_anio", "ingresos_propios", "canon", "canon_disponible", "saldo_canon", "predial",
             "arbitrio_limpieza", "arbitrio_serenazgo", "arbitrio_parques"]
_QUITAR = ["id_perfil", "con_alerta", "_run_id"]


@dataclass
class Base:
    B: pd.DataFrame            # municipalidad × año, números como float (sí/no → 1/0/NaN)
    BM: pd.DataFrame           # SIAF por municipalidad × año × mes, con los cortes
    orden: dict                # corte → {grupo: orden}
    ult_mes: dict              # año → último mes del SIAF (12 si el año está completo)

    def filtrar(self, ubigeos) -> "Base":
        """La misma base, solo con esas municipalidades (para los filtros de la app)."""
        u = set(ubigeos)
        return Base(self.B[self.B["ubigeo"].isin(u)], self.BM[self.BM["ubigeo"].isin(u)], self.orden, self.ult_mes)


def cargar_catalogo(gold: Path) -> dict:
    return yaml.safe_load(open(gold / "kpis.yaml", encoding="utf-8"))


def _a_numero(s: pd.Series) -> pd.Series:
    if str(s.dtype) in ("boolean", "bool") or pd.api.types.is_numeric_dtype(s):
        return s.astype("Float64").astype(float)
    return s


def construir_base(gold: Path) -> Base:
    """Una fila por municipalidad × año (las de fact_municipalidad_anio) con cortes, medidas y derivadas."""
    rd = lambda n: pd.read_parquet(gold / f"{n}.parquet")
    dm, dp, da, fma = rd("dim_municipalidad"), rd("dim_perfil"), rd("dim_anio"), rd("fact_municipalidad_anio")
    fs, fr, fe, fc = rd("fact_siaf"), rd("fact_renamu"), rd("fact_esat"), rd("fact_cuestionario")

    siaf_anio = fs.groupby(["ubigeo", "anio"], as_index=False)[CONCEPTOS].sum()
    cortes_perfil = [c for c in dp.columns if c not in ("id_perfil", "_run_id") and not c.endswith("_orden")]
    base = (fma.drop(columns="_run_id")
            .merge(dp.drop(columns="_run_id"), on="id_perfil", how="left")
            .merge(dm[["ubigeo", "municipalidad", "departamento", "provincia", "distrito", "tipo_municipalidad", "clasificacion"]],
                   on="ubigeo", how="left")
            .merge(siaf_anio, on=["ubigeo", "anio"], how="left")
            .merge(fr.drop(columns=_QUITAR), on=["ubigeo", "anio"], how="left")
            .merge(fe.drop(columns=_QUITAR).merge(fe[["ubigeo", "anio", "con_alerta"]].rename(columns={"con_alerta": "esat_alerta"}),
                                                  on=["ubigeo", "anio"]), on=["ubigeo", "anio"], how="left")
            .merge(fc.drop(columns=_QUITAR), on=["ubigeo", "anio"], how="left"))
    assert len(base) == len(fma)

    # Derivadas
    sig = (siaf_anio[["ubigeo", "anio", "saldo_canon"]].assign(anio=lambda d: d["anio"] - 1)
           .rename(columns={"saldo_canon": "saldo_canon_siguiente"}))
    base = base.merge(sig, on=["ubigeo", "anio"], how="left")
    ant = fe[["ubigeo", "anio", "con_alerta"]].assign(anio=lambda d: d["anio"] + 1).rename(columns={"con_alerta": "esat_alerta_anterior"})
    base = base.merge(ant, on=["ubigeo", "anio"], how="left")
    for h, col in [(fs, "siaf_alerta"), (fr, "renamu_alerta")]:
        base = base.merge(h.groupby(["ubigeo", "anio"], as_index=False)["con_alerta"].max().rename(columns={"con_alerta": col}),
                          on=["ubigeo", "anio"], how="left")
    base["autonomia"] = (base["ingresos_propios"] / base["ingreso_anio"]).where(base["ingreso_anio"] > 0)
    med = base.groupby(["anio", "clasificacion"])["autonomia"].transform("median")   # mediana nacional del grupo
    base["sobre_grupo"] = (base["autonomia"] > med).astype("boolean").where(base["autonomia"].notna())
    base["recaudacion_actual"] = base["recaudacion_actual_ordinaria"] + base["recaudacion_actual_coactiva"]
    base["recaudacion_anterior"] = base["recaudacion_anterior_ordinaria"] + base["recaudacion_anterior_coactiva"]
    base["recaudacion_esat"] = base["recaudacion_actual"] + base["recaudacion_anterior"]
    base["saldo_total"] = base["saldo_ordinario"] + base["saldo_coactivo"]
    base["personal_total"] = base["personal_planilla"] + base["personal_locacion"]
    base["canales_comparables"] = base["mesa_partes_virtual"].astype("Int64") + base["pago_web"].astype("Int64")
    base["tipo_municipalidad"] = base["tipo_municipalidad"].str.capitalize()
    base["area_coactiva_grupo"] = base["area_coactiva"].map({True: "Con área coactiva", False: "Sin área coactiva"}).fillna("Sin dato")
    base["pago_en_linea"] = base["pago_web"].map({True: "Con pago en línea", False: "Sin pago en línea"}).fillna("Sin dato")

    # Orden de los grupos de cada corte
    orden = {c: dict(zip(dp[c], dp[f"{c}_orden"])) for c in cortes_perfil}
    orden["clasificacion"] = dict(zip(dm["clasificacion"], dm["clasificacion_orden"]))
    orden["departamento"] = {d: i + 1 for i, d in enumerate(sorted(base["departamento"].dropna().unique()))}
    orden["tipo_municipalidad"] = {"Provincial": 1, "Distrital": 2}
    orden["area_coactiva_grupo"] = {"Con área coactiva": 1, "Sin área coactiva": 2, "Sin dato": 3}
    orden["pago_en_linea"] = {"Con pago en línea": 1, "Sin pago en línea": 2, "Sin dato": 3}

    B = pd.DataFrame({c: _a_numero(base[c]) for c in base.columns})
    for t in cargar_catalogo(gold)["atipicos"]:          # marcas atip_<id> (1/0)
        B[f"atip_{t['id']}"] = ev(t["condicion"], B).fillna(False).astype(float)
    BM = fs.drop(columns=_QUITAR).merge(B[["ubigeo", "anio", *orden]], on=["ubigeo", "anio"], how="left")
    for c in CONCEPTOS:
        BM[c] = BM[c].astype(float)
    ult_mes = dict(zip(da["anio"], da["ultimo_mes_siaf"].fillna(12).astype(int)))
    return Base(B, BM, orden, ult_mes)


def ev(expr: str, d: pd.DataFrame) -> pd.Series:
    """Evalúa una expresión de kpis.yaml sobre las columnas de d."""
    return eval(expr, {"__builtins__": {}, "abs": abs, "np": np}, {c: d[c] for c in d.columns})


def agregar(d: pd.DataFrame, k: dict, calculo: str) -> dict:
    """Valor de un KPI para el subconjunto d (ya filtrado por el universo)."""
    n = len(d)
    num = den = valor = np.nan
    if calculo == "suma":
        num = valor = float(ev(k["num"], d).sum()) if n else 0.0
    elif calculo == "conteo":
        num = valor = float(n)
    elif calculo == "ratio":
        num, den = (float(ev(k["num"], d).sum()), float(ev(k["den"], d).sum())) if n else (0.0, 0.0)
        valor = num / den if den else np.nan
    elif calculo == "mediana":
        r = (ev(k["num"], d) / ev(k["den"], d))[ev(k["den"], d) > 0] if n else pd.Series(dtype=float)
        n = int(r.notna().sum())
        valor = float(r.median()) if n else np.nan
    elif calculo == "proporcion":
        num = float(ev(k["condicion"], d).fillna(False).astype(bool).sum()) if n else 0.0
        den = float(n)
        valor = num / den if den else np.nan
    elif calculo == "correlacion":
        valor = float(ev(k["num"], d).corr(ev(k["den"], d))) if n > 2 else np.nan
    if k["unidad"] == "porcentaje" and calculo != "correlacion":
        valor = valor * 100
    return {"numerador": num, "denominador": den, "valor": valor, "n_municipalidades": int(n)}


def atipicos(base: Base, catalogo: dict) -> pd.DataFrame:
    """Los casos atípicos de la base, uno por fila: qué se reportó, contra qué se compara y qué se hace con él."""
    partes = []
    for t in catalogo["atipicos"]:
        d = base.B[base.B[f"atip_{t['id']}"] == 1]
        if d.empty:
            continue
        x = d[["anio", "ubigeo", "distrito", "departamento", "clasificacion"]].copy()
        x["anio"] = x["anio"].astype(int)
        for c in ("valor", "referencia"):
            x[c] = np.asarray(ev(t[c], d), dtype=float)
        partes.append(x.assign(id=t["id"], tipo=t["nombre"], posible=t.get("posible", False), fuente=t["fuente"], unidad=t["unidad"], valor_es=t["valor_es"],
                               referencia_es=t["referencia_es"], kpis=", ".join(t["kpis"]), tratamiento=t["tratamiento"]))
    cols = ["anio", "ubigeo", "distrito", "departamento", "clasificacion", "valor", "referencia", "id", "tipo", "posible", "fuente", "unidad",
            "valor_es", "referencia_es", "kpis", "tratamiento"]
    return pd.concat(partes, ignore_index=True) if partes else pd.DataFrame(columns=cols)


def universo(k: dict, base: Base, anio: int, meses: int | None = None) -> pd.DataFrame:
    """Filas del año que entran al KPI: las del `filtro` menos las de `excluir` (atípicos). Mensual: el SIAF hasta `meses` (por defecto, el último del año)."""
    if k.get("mensual"):
        m = meses or base.ult_mes[anio]
        d = base.BM[(base.BM["anio"] == anio) & (base.BM["mes"] <= m)]
        return d.groupby(["ubigeo", *base.orden], dropna=False, as_index=False)[CONCEPTOS].sum()
    d = base.B[base.B["anio"] == anio]
    if k.get("filtro"):
        d = d[ev(k["filtro"], d).fillna(False).astype(bool)]
    if k.get("excluir"):
        d = d[~ev(k["excluir"], d).fillna(False).astype(bool)]
    return d


def valor_total(k: dict, base: Base, anio: int, meses: int | None = None) -> dict:
    """La fila Total de un KPI en un año."""
    return agregar(universo(k, base, anio, meses), k, k.get("total", k["calculo"]))


def por_grupo(k: dict, base: Base, anio: int, corte: str) -> pd.DataFrame:
    """Un KPI por los grupos de un corte (simple) en un año, ordenado."""
    d = universo(k, base, anio)
    cal = k.get("grupos", k["calculo"])
    orden = base.orden.get(corte, {})          # cortes sin orden propio (p. ej. provincia): alfabético
    filas = [{"grupo": g, "grupo_orden": orden.get(g, 99), **agregar(x, k, cal)}
             for g, x in d.groupby(corte, dropna=False)]
    if not filas:                              # sin filas (p. ej. una municipalidad sin cuestionario): tabla vacía con sus columnas
        return pd.DataFrame(columns=["grupo", "grupo_orden", "numerador", "denominador", "valor", "n_municipalidades"])
    return pd.DataFrame(filas).sort_values(["grupo_orden", "grupo"]).reset_index(drop=True)


def calcular(k: dict, a0: int, a1: int, base: Base) -> pd.DataFrame:
    """Todas las filas de fact_kpi de un KPI: Total y grupos de cada corte, por año, con el valor del año anterior."""
    filas = []
    cal_t, cal_g = k.get("total", k["calculo"]), k.get("grupos", k["calculo"])
    for anio in range(a0, a1 + 1):
        d = universo(k, base, anio)
        hay_ant = bool(k.get("mensual")) or anio - 1 >= a0
        # El año anterior: mensual → los mismos meses; si no, el año completo
        d_ant = universo(k, base, anio - 1, base.ult_mes[anio]) if hay_ant and (anio - 1) in base.ult_mes else d.iloc[0:0]
        r = agregar(d, k, cal_t)
        ant = agregar(d_ant, k, cal_t)["valor"] if len(d_ant) else np.nan
        filas.append({"anio": anio, "corte": "total", "grupo": "Total", "subgrupo": None, "grupo_orden": 0, "subgrupo_orden": 0,
                      "calculo": cal_t, **r, "valor_anterior": ant})
        for corte in k.get("cortes", []):
            c1, c2 = (corte.split("+") + [None])[:2]
            claves = [c1] + ([c2] if c2 else [])
            ant_g = {}
            if len(d_ant):
                for g, x in d_ant.groupby(claves, dropna=False):
                    ant_g[g if isinstance(g, tuple) else (g,)] = agregar(x, k, cal_g)["valor"]
            for g, x in d.groupby(claves, dropna=False):
                g = g if isinstance(g, tuple) else (g,)
                filas.append({"anio": anio, "corte": corte, "grupo": g[0], "subgrupo": g[1] if c2 else None,
                              "grupo_orden": base.orden[c1].get(g[0], 99),
                              "subgrupo_orden": base.orden[c2].get(g[1], 99) if c2 else 0,
                              "calculo": cal_g, **agregar(x, k, cal_g), "valor_anterior": ant_g.get(g, np.nan)})
    out = pd.DataFrame(filas)
    out.insert(0, "id_kpi", k["id"])
    return out

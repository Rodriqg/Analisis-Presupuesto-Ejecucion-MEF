"""Conceptos del SIAF (ingreso del año, predial, canon…) como filtros de Spark sobre el clasificador de ingresos.

La definición vive en data/silver/siaf_mapeo.yaml: 03a la verifica sobre Bronze y 03b arma con ella
la tabla siaf_municipal (una fila por municipalidad × año, una columna por concepto).
Las funciones esperan las columnas del clasificador en minúsculas (rubro, generica, subgenerica…).
"""

from __future__ import annotations

from functools import reduce
from pathlib import Path

from pyspark.sql import Column
from pyspark.sql import functions as F

NIVELES = ["generica", "subgenerica", "subgenerica_det", "especifica", "especifica_det"]


def cargar_mapeo(ruta_yaml: Path) -> dict:
    """Lee data/silver/siaf_mapeo.yaml."""
    import yaml

    with open(ruta_yaml, encoding="utf-8") as f:
        return yaml.safe_load(f)


def clasificador() -> Column:
    """Código completo del clasificador de ingresos: '1.2.1.1.1'."""
    return F.concat_ws(".", *[F.col(c) for c in NIVELES])


def en_codigos(codigos: list[str]) -> Column:
    """La fila está en alguno de los códigos (un código incluye todo lo que está debajo)."""
    cl = clasificador()
    return reduce(lambda a, b: a | b, [(cl == c) | cl.startswith(c + ".") for c in codigos])


def condicion(defn: dict) -> Column:
    """Filtro de Spark de un concepto (ver el encabezado de siaf_mapeo.yaml)."""
    partes = []
    if defn.get("rubro"):
        partes.append(F.col("rubro").isin(defn["rubro"]))
    if defn.get("clasificador"):
        partes.append(en_codigos(defn["clasificador"]))
    if defn.get("excluir"):
        partes.append(~en_codigos(defn["excluir"]))
    saldo = defn.get("saldo", "excluye")
    if saldo == "excluye":
        partes.append(F.col("generica") != "9")
    elif saldo == "solo":
        partes.append(F.col("generica") == "9")
    elif saldo != "incluye":
        raise ValueError(f"saldo debe ser excluye, incluye o solo: {saldo!r}")
    return reduce(lambda a, b: a & b, partes) if partes else F.lit(True)


def montos_por_concepto(df, conceptos: dict, medida: str = "monto_recaudado", por=("ubigeo", "anio")):
    """Una fila por `por` con una columna por concepto (suma de la medida, en double)."""
    return df.groupBy(*por).agg(
        *[F.sum(F.when(condicion(d), F.col(medida).cast("double")).otherwise(0.0)).alias(n) for n, d in conceptos.items()]
    )

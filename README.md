# Presupuesto y Ejecución de Ingresos Municipales (MEF)

Examen final de BI. Es un pipeline con **arquitectura Medallion** (Bronze → Silver → Gold) en **PySpark local + Jupyter**, sobre la ejecución de ingresos de los gobiernos locales del Perú. Termina en 6 dashboards de Power BI y un control de calidad de datos documentado.

- Diseño, fases y reglas del proyecto: [`ARQUITECTURA.md`](ARQUITECTURA.md)
- Interpretación de cada capa: `data/<capa>/<capa>.md`, junto a sus notebooks

## Ver los dashboards (sin correr nada)

Los datos de Gold ya vienen en el repositorio. En Windows: **Code → Download ZIP**, descomprimir y doble clic en `ver_dashboards.bat` (necesita Python 3.11 o superior). Guía para preparar la exposición: [`analisis/guion/README.md`](analisis/guion/README.md).

## Requisitos

| Componente | Versión probada | Nota |
| --- | --- | --- |
| Python | 3.14 | dentro de `.venv/` |
| Java | OpenJDK 21 | PySpark 4.x exige Java 17 o 21 |
| PySpark | 4.3.0 | modo `local[*]` |
| RAM | ~8 GB | Spark usa 4 GB para el driver (`config.yaml`) |
| Disco | ≥ 15 GB libres | cada archivo anual del SIAF pesa entre 300 y 580 MB |

## Instalación

```bash
# 1. Java (Ubuntu/WSL)
sudo apt install openjdk-21-jdk

# 2. Entorno de Python
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 3. Registrar el kernel de Jupyter que usan los notebooks
.venv/bin/python -m ipykernel install --user --name final-bi --display-name "Python (Final BI)"
```

## Correr todo

```bash
.venv/bin/python correr_todo.py
```

Descarga los datos (unos 7 GB) y corre los notebooks en orden: `01` → `01b` → `03b` → `04b` → `04c` → `05b` → `06a` → `07` → `06b`. Si se corta, continúa con `correr_todo.py --desde <notebook>`, por ejemplo `--desde 06a`. Luego, los dashboards:

```bash
cd consumo/streamlit
../../.venv/bin/streamlit run app.py
```

## Verificar el entorno (Fase 0)

Abre `data/00_prueba_spark.ipynb` con el kernel **Python (Final BI)** y ejecuta todas las celdas. El notebook crea una sesión de Spark, lee un CSV pequeño y escribe y lee Parquet.

## Estructura

```
config.yaml   configuración única: rutas, años, Spark, fuentes (URLs) y reglas de calidad
src/          recursos Python reutilizables (config, spark, bronze, perfilado, silver, renamu, auditoria)
data/         una carpeta por capa con sus notebooks, su .md y su bitácora:
              bronze/ (CSV crudo, última versión) · silver/ · gold/ (Parquet) · quarantine/ · auditoria/
consumo/      Power BI, Streamlit y modelo (leen solo de Gold)
.spark_tmp/   archivos temporales de Spark (no se versiona; en WSL /tmp está en memoria)
```

### Notebooks (en orden de ejecución)

| Capa | Notebook | Qué hace | Salida |
| --- | --- | --- | --- |
| — | `data/00_prueba_spark.ipynb` | Prueba del entorno | — |
| Bronze | `data/bronze/01_bronze_descarga.ipynb` | Descarga las 3 fuentes; solo sobrescribe si el servidor publicó una versión nueva | `data/bronze/<fuente>/` + `manifest.json` |
| Bronze | `data/bronze/01b_bronze_manual.ipynb` | Registra los 7 PDF de clasificación del MEF (vienen en git: no se pueden descargar de forma automática) | `manifest.json` |
| Bronze | `data/bronze/02_bronze_perfilado.ipynb` | Exploración de los CSV (no modifica datos) | — |
| Silver | `data/silver/03a_silver_siaf_mapeo.ipynb` | SIAF: conceptos de los KPIs (predial, canon…) sobre el clasificador | `data/silver/siaf_mapeo.yaml` |
| Silver | `data/silver/03b_silver_siaf.ipynb` | SIAF: municipalidades del nivel M, limpieza, cuadre y conceptos por municipalidad × año | `data/silver/siaf_ingreso/` (12,7 millones de filas) · `data/silver/siaf_municipal/` (156 238 filas, por mes) |
| Silver | `data/silver/04a_silver_sismepre_mapeo.ipynb` | SISMEPRE: formularios, versiones del ESAT y preguntas | `data/silver/sismepre_mapeo.yaml` |
| Silver | `data/silver/04b_silver_sismepre.ipynb` | SISMEPRE: meta, ESAT y cuestionario | `data/silver/sismepre_entidad/`, `sismepre_esat/`, `sismepre_cuestionario/` |
| Silver | `data/silver/04c_silver_clasificacion.ipynb` | Clasificación municipal A–G del MEF | `data/silver/mef_clasificacion/` |
| Silver | `data/silver/05a_silver_renamu_mapeo.ipynb` | RENAMU: selección de variables y códigos por edición | `data/silver/renamu_mapeo.yaml` |
| Silver | `data/silver/05b_silver_renamu.ipynb` | RENAMU: variables de los KPIs (2021–2026), limpieza, reglas de calidad y cuadre | `data/silver/renamu_municipal/` (11 313 filas) |
| Gold | `data/gold/06a_gold_modelo.ipynb` | Modelo estrella: 4 dimensiones y 5 hechos (SIAF por mes), perfil por municipalidad × año, reglas y cuadre con Silver | `data/gold/dim_*.parquet`, `data/gold/fact_*.parquet` |
| Gold | `data/gold/07_gold_kpis.ipynb` | 55 KPIs definidos en `kpis.yaml` (se corre antes de `06b`) | `data/gold/dim_kpi.parquet`, `fact_kpi.parquet` |
| Gold | `data/gold/06b_gold_auditoria.ipynb` | Modelo de auditoría: corridas, tablas, reglas, volúmenes, embudo de filas con su motivo, cambios y alertas | `data/gold/aud_*.parquet` |

Cada notebook que descarga o transforma datos escribe una línea en la bitácora de su capa, y la auditoría las junta en `data/auditoria/volumenes.parquet` (filas, tamaño y fecha de los datos por capa y fuente).

Uso de `src/` desde un notebook:

```python
import sys
from pathlib import Path
RAIZ = next(p for p in (Path.cwd(), *Path.cwd().parents) if (p / "ARQUITECTURA.md").exists())
sys.path.insert(0, str(RAIZ))

from src.config import cargar_config, cargar_fuentes, ruta
from src.spark import crear_sesion

spark = crear_sesion()
```

## Estado

| Fase | Estado |
| --- | --- |
| 0 — Preparación | ✅ Cerrada (2026-11-20) |
| 1 — Bronze: descarga y perfilado | ✅ Cerrada · `data/bronze/` (sobrescritura validada y bitácora por fuente, 2026-11-22) |
| 2 — Silver | ✅ SIAF · SISMEPRE · RENAMU (`data/silver/`); falta la corrida final desde cero |
| 3 — Gold | 🔄 `06a_gold_modelo` ✅ (estrella de 4 dimensiones y 5 hechos) y `06b_gold_auditoria` ✅ (embudo de filas de Bronze a Gold); falta `07` (KPIs) |
| 4 — Consumo (Power BI) | — |
| 5 — Modelo predictivo (opcional) | — |

## Reglas de trabajo

- Los datos solo fluyen hacia abajo: Bronze → Silver → Gold.
- Bronze guarda la última versión de cada fuente: si el servidor publica una nueva, se valida y sobrescribe la anterior; nunca se edita su contenido (D-014).
- Nada se corrige a mano: todo se regenera ejecutando los notebooks.
- Las filas que fallan una regla crítica van a `data/quarantine/` con su motivo.

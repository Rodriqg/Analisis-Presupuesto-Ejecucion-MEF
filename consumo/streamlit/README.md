# App de los dashboards (Streamlit)

Lee solo de Gold (`data/gold/*.parquet` y `data/gold/kpis.yaml`). Los KPIs se calculan con `src/kpis.py`, el mismo motor que escribe `fact_kpi` en el notebook `07_gold_kpis`. Sin filtros, las tarjetas coinciden con `fact_kpi`, y la página lo comprueba al pie. Con filtros (clasificación, departamento, provincia, distrito), los KPIs se calculan en vivo con las fórmulas de `kpis.yaml`.

**Ejecutar** (desde esta carpeta, para que tome el tema de `.streamlit/config.toml`):

```bash
cd consumo/streamlit
../../.venv/bin/streamlit run app.py
```

**Verla en otra PC sin correr el pipeline:** los Parquet de Gold no están en git. Pide el archivo `gold_final_bi.zip` y descomprímelo en la raíz del proyecto (deja los archivos en `data/gold/`). Para la app no hacen falta Java ni Spark: basta con `pip install streamlit==1.68.0 plotly==7.2.0 pandas==3.1.1 pyarrow==26.0.1 PyYAML==6.0.3`.

Se abre en <http://localhost:8501>. Antes tienen que existir los Parquet de Gold: correr `06a`, `06b` y `07`.

| Archivo | Qué es |
| --- | --- |
| `app.py` | Entrada y navegación entre dashboards |
| `comun.py` | Carga de Gold (en caché), filtros, tarjetas, formato es-PE y estilo de los gráficos |
| `paginas/d1_panorama.py` | Dashboard 1 — Panorama financiero y dependencia (KPIs 1.0 a 1.5) |
| `datos/departamentos_peru.json` | Límites de los departamentos para el mapa (GeoJSON de los departamentos del Perú) |

**Diseño:** filtros arriba, una fila de tarjetas y cuatro gráficos (como `metricas/Dashboards_boceto.docx`). Colores de la paleta validada: azul, naranja y agua para las series; azul secuencial para el mapa.

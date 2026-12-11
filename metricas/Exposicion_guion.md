# Guion de la exposición · Examen final (22 minutos)

| Bloque | Tiempo | Idea fuerza |
| --- | --- | --- |
| 1. Análisis del caso | 4 min | Las municipalidades dependen de transferencias; nadie cruza las 3 fuentes que explican por qué |
| 2. Solución técnica | 4 min | Pipeline Medallion trazable: cada fila y cada KPI se pueden rastrear hasta la fuente |
| 3. Dashboards y storytelling | 10 min | Un solo hilo: dependencia → recaudación → catastro → cobranza → servicios → herramientas → confianza en el dato |
| 4. Lecciones aprendidas | 4 min | Qué haríamos distinto para llegar más rápido al mismo resultado |

Las cifras son de 2025 (año completo) y salen de `fact_kpi` (Gold). Se verificaron recalculándolas desde Silver.

---

## 1. Análisis del caso (4 min)

**Diapositiva 1 · El problema**
- El Perú tiene 1 892 municipalidades. En 2025 recibieron **S/ 31 598 millones** de ingreso, pero solo **30,5 %** lo generaron ellas mismas (autonomía fiscal).
- La brecha es enorme. Lima Metropolitana (C) se financia en **81 %** con recursos propios; los distritos rurales (G), en **4,3 %**. En G, el **59 %** del ingreso es canon.
- **Pregunta general:** ¿las municipalidades tienen capacidad para generar y gestionar sus propios ingresos?

**Diapositiva 2 · Por qué hace falta cruzar fuentes**

| Fuente | Entidad | Qué aporta |
| --- | --- | --- |
| SIAF | MEF | Cuánto recauda cada municipalidad, por mes y por rubro |
| RENAMU | INEI | Con qué recursos cuenta: personal, servicios, canales digitales |
| SISMEPRE | MEF | Clasificación A–G, meta del predial, emisión, cobranza, deuda y prácticas de la oficina de rentas |
| Clasificación municipal | MEF | Lista oficial de tipos A–G (7 PDF): completa la clase de 442 municipalidades que el SISMEPRE no trae |

- Cada fuente por separado responde *cuánto*. Solo cruzadas responden *por qué*. Por eso cada KPI combina al menos dos fuentes: la tasa sale del SIAF y se corta por una dimensión del RENAMU o del SISMEPRE.
- Llave de cruce: `ubigeo` + año. El SISMEPRE se une al SIAF por `sec_ejec`.

**Diapositiva 3 · Decisiones que el tablero debe apoyar**
- **MEF:** a qué municipalidades priorizar con asistencia técnica y con el sistema gratuito de recaudación (SRTM).
- **Municipalidad:** dónde pierde ingresos: catastro, fiscalización, cobranza o arbitrios.
- **Usuarios por perfil:** se compara siempre dentro de la misma clasificación A–G, porque no hay datos de población.

---

## 2. Solución técnica (4 min)

**Diapositiva 4 · Arquitectura Medallion**

```
MEF / INEI ─► BRONZE (CSV crudo + manifest con hash) ─► SILVER (Parquet limpio + cuarentena) ─► GOLD (estrella + KPIs) ─► Streamlit
                          └──────────── bitácora de cada notebook ─► modelo de auditoría aud_* ────────────┘
```

| Capa | Qué hace | Volumen |
| --- | --- | --- |
| Bronze | Descarga trazable: URL, fecha, sha256 y filas en `manifest.json`; guarda la última versión. Las fuentes que no se pueden bajar solas (PDF del MEF) se registran igual, con su hash | SIAF 15,2 M filas · RENAMU 2,2 M (1 109 archivos) · SISMEPRE 494 mil · clasificación MEF 1 891 |
| Silver | Tipado, limpieza, mapeo de códigos por edición y reglas de calidad (alerta, cuarentena o detención) | SIAF a 156 mil filas municipalidad × mes; RENAMU 11 313; ESAT 5 366 |
| Gold | Estrella de 4 dimensiones y 5 hechos, más la estrella de KPIs `dim_kpi` + `fact_kpi` | 13 221 municipalidades-año · 55 KPIs · 2 921 valores |

**Diapositiva 5 · Lo que hace confiable la solución**
- **Stack:** PySpark 4.3 local + Jupyter, Parquet desde Silver y un solo `config.yaml`.
- **Calidad:** 69 reglas, cada una con severidad y acción. Ninguna fila se pierde en silencio: Silver + cuarentena + fuera de alcance = Bronze.
- **KPIs como catálogo:** `kpis.yaml` define fórmula, filtro, meta y cortes. Un solo motor (`src/kpis.py`) calcula Gold y la app, así que el dashboard sin filtros coincide exactamente con `fact_kpi`.
- **Verificación:**
  - 1 919 valores (55 KPIs × año × clasificación) recalculados con pandas directo, sin el motor, coinciden con Gold;
  - todos los gráficos coinciden con `fact_kpi`;
  - sin errores en el barrido de casos límite (municipalidades sin RENAMU, sin ESAT, sin cuestionario, sin clasificación).

---

## 3. Dashboards y storytelling (10 min)

**Hilo:** seguimos el dinero de una municipalidad. ¿Depende de otros? ¿Cobra sus impuestos? ¿Conoce su base? ¿Cobra lo que emite? ¿Cobra por sus servicios? ¿Tiene herramientas? Y al final: ¿podemos confiar en estos datos?

Formato de cada dashboard: filtros arriba (año, clasificación, departamento, provincia, municipalidad), 3 tarjetas y 4 gráficos. Cada tarjeta indica si cumple su meta.

| # | Tiempo | Qué mostrar | Frase para decir |
| --- | --- | --- | --- |
| **1 · Panorama** | 1:30 | Tarjetas, autonomía por clasificación y el mapa (clic en un departamento y bajar a la provincia) | "Solo 30,5 % del ingreso es propio. En los distritos rurales (G) es 4,3 % y el canon pesa 59 %. Y del canon disponible, 73 % no se arrastra: se usa en el año." |
| **2 · Tributaria** | 1:15 | Predial por trabajador de rentas y autonomía según prácticas | "El predial llegó a S/ 3 148 millones. Las municipalidades con 4–6 buenas prácticas tienen una autonomía mediana de 34 %; las de 0–1, de 7 %. La gestión importa." |
| **3 · Catastro** | 1:15 | Tarjeta de fiscalización con los años que tomaría y la mancuerna plan / uso / área de catastro | "Se fiscaliza 4,5 % del padrón al año: a ese ritmo tomaría unos 22 años revisarlo entero. 76 % tiene área de catastro, pero solo 3 % tiene un plan catastral." |
| **4 · Cobranza** | 1:15 | Cobranza contra emisión, con la marca del año anterior, y la deuda en meses de predial | "La cobranza subió de 51 % (2020) a 73 %, y la deuda bajó de 9,9 a 4,9 meses de predial (mediana): mejora real." |
| **5 · Servicios** | 1:15 | Mapa de calor ¿cobran lo que prestan? y columnas por quintil | "De las que recogen basura, solo 34 % cobra el arbitrio de limpieza: 99 % en A, 10 % en G. Y el 91 % cuida áreas verdes, pero solo 1 de cada 5 cobra por ello. Las más autónomas (Q5) prestan serenazgo en 86 %, las menos (Q1) en 48 %." |
| **6 · Digitalización** | 1:15 | Canales por quintil y uso del SRTM con la marca del año anterior | "62 % ya tiene al menos un canal digital, casi todo mesa de partes virtual; el pago web apenas llega a 3,5 %. Solo 18 % usa el sistema gratuito del MEF: es la palanca más barata." |
| **A · Calidad** | 1:00 | Concordancia ESAT–SIAF, estado por fuente y tabla de registros a revisar | "¿Confiamos en esto? El predial del ESAT y el del SIAF coinciden en 99,8 %. SIAF y RENAMU llegan casi completos; el hueco está en el SISMEPRE. En 2025 hay 137 registros a revisar: 108 se quedan porque son posibles y 29 salen solo del KPI que distorsionan. Por ejemplo, en 2023 la fiscalización pasa de 5,7 % a 2,9 %." |
| **B · Pipeline** | 0:30 | Destino de cada fila de Bronze y panel de cuarentena y alertas | "Cada fila de Bronze tiene destino conocido y cada regla deja evidencia. Solo 9 filas quedaron en cuarentena: comillas mal cerradas en texto libre, ninguna afecta un KPI." |

**Cierre (≈ 15 s):** "La capacidad fiscal no depende solo de la riqueza del distrito: depende de gestión (prácticas, catastro, cobranza, herramientas). Ahí es donde el MEF puede intervenir."

Tip para la demo: elige una municipalidad que conozcan (por ejemplo, Cayma en Arequipa) y recorre con ella los 6 dashboards. El filtro se vuelve a elegir en cada página.

**Si preguntan por los registros a revisar:** son valores fuera de lo esperado. Los atípicos son los que además se excluyen: legibles pero imposibles (más predios fiscalizados que predios) o muy improbables (deber más de 10 veces lo emitido). Lo que cobra entre 1 y 10 veces lo emitido (la mayoría de los 137) **no** se excluye: puede pasar si la emisión no se actualizó.

**Si preguntan por la cuarentena:** son filas que no se pudieron leer bien. No entran a Silver y se guardan aparte con su motivo.

---

## 4. Lecciones aprendidas (4 min) · "Si empezáramos de cero…"

| # | Qué haríamos | Por qué nos habría acelerado |
| --- | --- | --- |
| 1 | **Empezar por las preguntas y los KPIs, y recién después construir Silver** (diseño hacia atrás) | Silver del RENAMU se cerró el 22/11 solo con Finanzas (`renamu_finanzas`). Los KPIs (27/11–04/12) pidieron servicios, personal y canales: hubo que volver a mapear el RENAMU (`renamu_municipal`) y Silver del SIAF y del SISMEPRE recién se cerró el 09/12 |
| 2 | **Mapear los diccionarios de todas las ediciones al inicio** | En el RENAMU el mismo dato cambia de código entre ediciones, y el SISMEPRE trae varias versiones del mismo valor. El mapeo (`renamu_mapeo.yaml`) se volvió la fuente única, pero llegó tarde |
| 3 | **Un catálogo de KPIs en YAML y un solo motor de cálculo desde el día 1** | Cuando Gold y el dashboard usan el mismo código, no hay que conciliar cifras: un cambio de fórmula (por ejemplo, excluir atípicos del ESAT) se hace en un solo lugar |
| 4 | **Reglas de atípicos antes de los dashboards** | Una emisión de S/ 245 M en Jayanca hundía la cobranza de la clase F a 7 % (el valor real es 46 %). Se detectó al mirar el gráfico, no en Silver |
| 5 | **Bitácora y auditoría automáticas desde la primera ejecución** | Sirvieron para explicar cada fila, pero se añadieron capa por capa. Con un esquema común desde el inicio, el modelo `aud_*` habría salido gratis |
| 6 | **Trabajar con una muestra pequeña y un orquestador** | Cada corrida completa tarda minutos (15 M de filas del SIAF). Una muestra fija de municipalidades y un notebook orquestador acortan cada iteración |
| 7 | **Bocetar los dashboards con datos reales antes de pulirlos** | La mitad de los ajustes de diseño (descripciones largas, vistas repetidas, todo en barras) aparecieron al ver el gráfico con datos |

**Frase final:** "La mayor parte del tiempo se fue en entender y limpiar las fuentes. Definir antes qué se quiere medir es lo que más acorta un proyecto de BI."

---

### Checklist antes de exponer
- [ ] Levantar la app: `cd consumo/streamlit && ../../.venv/bin/streamlit run app.py` (dejarla abierta en el dashboard 1, año 2025).
- [ ] Tener capturas de respaldo por si falla la demo.
- [ ] Ensayar con cronómetro: el bloque 3 es el más largo, a unos 75 s por dashboard.

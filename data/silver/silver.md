# Capa Silver: interpretación de los notebooks

Este documento acompaña a los notebooks de `data/silver/` y sigue su orden.

| Notebook | Fuente | Estado |
| --- | --- | --- |
| `03a_silver_siaf_mapeo.ipynb` | SIAF: conceptos de los KPIs (predial, canon…) y verificación de `siaf_mapeo.yaml` | ✅ |
| `03b_silver_siaf.ipynb` | SIAF: tablas Silver `siaf_ingreso` (detalle mensual) y `siaf_municipal` (conceptos por municipalidad × año × mes) | ✅ |
| `05a_silver_renamu_mapeo.ipynb` | RENAMU: selección de variables de los KPIs y verificación de `renamu_mapeo.yaml` | ✅ |
| `05b_silver_renamu.ipynb` | RENAMU: tabla Silver `renamu_municipal` (variables de los KPIs, 2021–2026) | ✅ |
| `04a_silver_sismepre_mapeo.ipynb` | SISMEPRE: formularios, versiones del ESAT y preguntas; verificación de `sismepre_mapeo.yaml` | ✅ |
| `04b_silver_sismepre.ipynb` | SISMEPRE: tablas Silver `sismepre_entidad`, `sismepre_esat`, `sismepre_cuestionario` | ✅ |

---

## 03a — SIAF: mapeo de conceptos

Las 36 columnas del SIAF son las mismas en los 18 años, así que no hace falta elegir columnas. El mapeo es otro: el SIAF registra cada ingreso con un **clasificador** (rubro + código de cinco niveles), y los KPIs usan **conceptos** como "predial" o "canon". El `03a` decide qué códigos forman cada concepto. Trabaja sobre Bronze 2020–2026 (municipalidades del nivel M), igual que `04a` y `05a`.

**Mapeo:** `data/silver/siaf_mapeo.yaml`. Las funciones están en `src/siaf.py`: el `03a` verifica con ellas y el `03b` arma `siaf_municipal` con las mismas.

| Concepto | Filtro | 2025 (millones de S/) | KPIs |
| --- | --- | --- | --- |
| `ingreso_anio` | todo, sin saldos de balance (genérica 9) ni endeudamiento (genérica 8) | 31 598 | contexto D1 · 1.1 · 1.3 · 2.3 · 5.2 · 6.1 · 6.2 |
| `ingresos_propios` | rubros 08 + 09, sin saldos | 9 637 | 1.1 · 1.2 · 1.4 · 2.3 · 2.4 · 5.2 · 6.1 · 6.2 |
| `canon` | rubro 18, sin saldos | 12 156 | 1.3 |
| `canon_disponible` | rubro 18, con saldos | 17 730 | 1.5 |
| `saldo_canon` | rubro 18, solo saldos | 5 574 | 1.5 (el de *t + 1*) |
| `predial` | `1.2.1.1.1` + `1.2.1.1.2` | 3 148 | contexto D2 · 2.1 · 2.4 · 3.3 · 4.3 · A.2 · A.4 |
| `arbitrio_limpieza` | `3.3.9.2.23` | 988 | contexto D5 · 5.1 · 5.4 |
| `arbitrio_serenazgo` | `3.3.9.2.24` | 612 | contexto D5 · 5.1 · 5.3 |
| `arbitrio_parques` | `3.3.9.2.27` | 411 | contexto D5 |

**Hallazgos y decisiones:**
- **Endeudamiento fuera del ingreso del año** (decisión 2026-12-08):
  - es todo del rubro 19 (operaciones de crédito);
  - fue de S/ 7 160 y 7 693 millones en 2020–2021 y bajó a S/ 1 700–2 500 millones desde 2023;
  - con él, la autonomía de 2020 daba 20,7 %; sin él, 29,3 %. La diferencia era por los préstamos.
  - `KPIs_dashboards.md` se corrigió: definición, resultados principales y lecturas por recalcular.
- **Predial:** predial más predial por regularización tributaria. Este último código existe desde 2021 y explica S/ 424 millones del salto de 2020 a 2021. La alcabala (compraventa de inmuebles) no entra.
- **Arbitrios:**
  - ningún código se llama "arbitrio"; son servicios del grupo `3.3.9.2` (rubro 09);
  - entran limpieza y serenazgo, que usan los KPIs;
  - parques y jardines entra desde el 2026-12-11, solo para el total de arbitrios del dashboard 5.
- **Estabilidad:** los 4 códigos elegidos tienen un solo nombre en todos los años y siempre el mismo rubro.
- **Canon:** canon disponible = canon + saldo de canon, exacto en todos los años.

---

## 03b — SIAF: tablas `siaf_ingreso` y `siaf_municipal`

**Flujo:** igual que `05b`. Primero la tabla de detalle (`siaf_ingreso`) y, en la parte 7, la tabla por municipalidad × año con los conceptos del `03a` (`siaf_municipal`). Corre en unos 6 minutos y guarda una caché en disco (`.spark_tmp/`) para no releer los 7,3 GB en cada paso.

### 1. Archivos y columnas
- **Archivos:** se usan los 18 (2009–2024 anual, 2025–2026 *Diario*). Los *Mensual* no se descargan (D-005).
- **Filas:** solo el nivel **M** y, dentro de él, las **municipalidades**.
  - E (nacional) y R (regional) no son municipalidades y no se cruzan con el RENAMU ni el SISMEPRE.
  - Las mancomunidades son asociaciones de municipalidades: usan el `ubigeo` de su sede y sumarlas contaría dos veces las transferencias de sus socias.
  - Todo se cuenta como *fuera de alcance*.
- **Columnas:** se quitan 6 sin información en el nivel M (`NIVEL_GOBIERNO`, `SECTOR`, `PLIEGO` y sus nombres). Se conservan el período, la ejecutora, la ubicación, el clasificador (código y nombre) y los montos.

### 2–3. Carga y diagnóstico
| Hallazgo | Resultado |
| --- | --- |
| Filas cargadas = manifest | 15 204 055 en los 18 archivos |
| Fuera de alcance | 2 457 615 (E 927 613 · R 1 525 420 · mancomunidades 4 582) |
| Códigos de ubicación de 1 dígito, ubicación vacía, año o mes inválidos | 0 en municipalidades. Los de 1 dígito del perfilado eran de mancomunidades |
| Ejecutoras que cambian de nombre dentro del año | 11 casos: NAZCA → NASCA, ECHARATI → ECHARATE, MOLINO → MOLINOS, Lima como PROVINCIAL en julio de 2016, … |
| Filas repetidas por la llave de negocio | 74 filas en 37 llaves. Aparecen **cuando la ejecutora cambió de nombre a mitad de año**: la misma partida quedó con el nombre anterior y con el nuevo. Las 291 del perfilado incluían todos los niveles |
| Montos no numéricos | 0 |
| Recaudado negativo | 1 575–7 802 por año (devoluciones y extornos) |
| Filas con todos los montos en 0 | 5–33 % según el año; **se conservan** |

### 4. Limpieza
| Paso | Qué hace |
| --- | --- |
| 4.1 | Alcance: municipalidades del nivel M |
| 4.2 | Se quitan 6 columnas sin información y el resto pasa a minúsculas (`anio`, `mes`) |
| 4.3 | Espacios sobrantes, sobre todo en los nombres |
| 4.4 | `ubigeo` = departamento + provincia + distrito (2 dígitos cada uno) |
| 4.5 | `tipo_municipalidad` según el nombre. **Lima va siempre como PROVINCIAL** (en 2010–2012 figura como "PROVINCIAL DE LIMA") |
| 4.6 | `anio` y `mes` a entero, montos a `decimal(18,2)` (0 no convertidos) |
| 4.7 | Consolidación de las 74 copias en 37 filas, sumando los montos. Queda el **nombre principal del año** (el que se usó en más meses) |
| 4.8 | `anio_parcial` (2026 llega hasta noviembre) |
| 4.9 | Tabla normalizada, antes de las reglas: 37 columnas con su tipo y nulos (ninguno). Comparación por año: carga cruda = fuera de alcance + consolidadas + tabla normalizada, en los 18 años. Registro de cambios de todos los pasos (4.1–4.8) y filas de ejemplo |

### 5. Reglas de calidad
Se ejecutan en una celda con un solo resumen. 5.1 muestra el cuadre.
- **Cuarentena** (`SLV-F1-001` a `003`): 0.
- **Registrar:**
  - `SLV-F1-004`: lo fuera de alcance, contado;
  - `SLV-F1-005`: 37 filas consolidadas;
  - `SLV-F1-006`: 0, cada `sec_ejec` tiene un solo `ubigeo` por año;
  - `SLV-F1-007`: 72 301 filas con recaudado negativo.
- **Detener:**
  - `SLV-TODAS-001`, privacidad: OK;
  - `SLV-F1-008`, montos por año: OK en los 18 años;
  - `SLV-TODAS-002`, filas por archivo: OK.

### 6. Escritura
- **Silver:** `data/silver/siaf_ingreso/`, Parquet particionado por `anio`: **12 746 403 filas, 41 columnas y 201 MB** (frente a 7,3 GB de CSV). La cuarentena queda vacía.
- **Trazabilidad:** `_run_id`, `_fecha_proceso_utc`, `_fuente` y, por fila, `_archivo_origen`, `_sha256_origen`, `_fecha_descarga` y `_filas_origen`.
- **Bitácora:** el bloque `volumenes` registra silver F1 con 12 746 403 filas y datos de las descargas del 2026-11-20 y 2026-11-22. En `data/auditoria/volumenes.parquet` aparece debajo de Bronze F1.

### 7. Tabla `siaf_municipal`
- **Qué es:** `siaf_ingreso` de 2020–2026 sumado por municipalidad × año × mes, con una columna por concepto de `siaf_mapeo.yaml`. Así el SIAF llega a Gold igual que el RENAMU y el SISMEPRE: con variables con nombre.
- **Por qué por mes:** para comparar el año en curso con el mismo período del año anterior y ver la estacionalidad (el predial se paga sobre todo en febrero). El total del año es la suma de los meses.
- **Tamaño:** 156 238 filas (13 220 municipalidades × año: de 1 874 en 2020 a 1 892 en 2025–2026), 21 columnas, 7 archivos (uno por año).
- **Meses con datos:** cada año, de 1 849 a 1 887 municipalidades informan los 12 meses. En 2026, 1 565 llegan a noviembre y 307 a octubre.
- **Otras columnas:**
  - `ubigeo`, `sec_ejec`, `ejecutora_nombre` (la del último mes del año), `tipo_municipalidad`;
  - `mes`, `anio_parcial`, `ultimo_mes` (2026 llega hasta noviembre);
  - `_alertas`, `_filas_origen` (filas de `siaf_ingreso` que suma) y la trazabilidad.
- **7.2 Tabla normalizada:** tipos y nulos (0 nulos), totales por año y el ejemplo de Lima (`150101`).
- **`SLV-F1-010` (detener), cuadre: OK en los 83 meses.**
  - ingreso del año + endeudamiento + saldos de balance = todo el recaudado;
  - cada concepto suma lo mismo que en `siaf_ingreso`.
- **`SLV-F1-009` (registrar), coherencia: se revisa el total del año (un mes negativo suelto es normal). 17 municipalidades × año con alerta, marcadas en todos sus meses.** Por ejemplo, ingresos propios negativos o predial mayor que los ingresos propios. 10 son de 2026. Todas tienen un extorno sin compensar. Se conservan y se marcan; los KPIs con cocientes las excluyen si el denominador es ≤ 0.

### 8–9. Bitácora y resumen
- La bitácora trae un bloque `volumenes` por tabla. En `data/auditoria/volumenes.parquet`, Silver F1 aparece con `siaf_ingreso` y `siaf_municipal`.

**Para Gold:**
- `siaf_municipal` entra a `fact_siaf` tal cual (llave `ubigeo` + `anio` + `mes`).
- `dim_municipalidad` toma el último nombre de cada `ubigeo`.
- 2026 queda marcado como año parcial.

---

## 04a — SISMEPRE: mapeo de formularios y preguntas

**Para qué sirve el SISMEPRE en el proyecto:**
- da la **clasificación A–G** de las municipalidades (el filtro de todos los dashboards);
- da el **ESAT**: emisión, cobranza y deuda del impuesto predial;
- da el **cuestionario** de gestión tributaria (fiscalización, catastro, cobranza, sistemas).

### 1. Las 7 tablas

| Tabla | Qué es | Uso |
| --- | --- | --- |
| `entidad_estado` | Municipalidades con meta del predial, por año y periodo, con su clasificación | Clasificación A–G y universo |
| `esat_estadistica_atm` | Estadística del predial (ESAT) | Montos del predial |
| `respuestas` | Respuestas al cuestionario | Prácticas de gestión |
| `preguntas`, `formulario`, `estadistica`, `ano_aplicacion` | Catálogos | Para interpretar las anteriores |

- Las filas cargadas coinciden con el manifest en las 7 tablas.
- `respuestas` tiene **9 filas dañadas** (comillas sin escapar), que van a cuarentena (`SLV-F2-001`).
- `entidad_estado` trae `CORREO` y `USUARIO_ENVIO_ID`. Son datos personales y no pasan a Silver.

### 2. Formularios

Cada **año de aplicación** (el año en que el MEF aplica la meta) tiene uno o dos **periodos**, y en cada uno hay dos grupos de formularios:
- **2A–2F, cuestionario.** Se responde en un solo periodo: el 1 en 2022 y 2026, el 2 en 2023–2025. La aplicación 2021 no lo trae.
- **ESAT:** 3A emisión inicial, 3B recaudación, 3C saldos por cobrar, 3D emisión final (desde 2023). Los 4A–4E son de arbitrios y quedan fuera de alcance.

**Los formularios se identifican por la abreviatura, no por el número ni por el título:**
- el `FORMULARIO_ID` cambia (desde 2025, periodo 2, el 3A pasa del 6 al 7);
- el título no siempre coincide (en 2021 el 3A se titula "2A…");
- **los arbitrios (4B, 4C) escriben en las mismas columnas que el predial.** Sin el filtro por abreviatura, se sumarían al predial.

### 3. Clasificación A–G y universo

| Aplicación | A | B | C | D | E | F | G | Universo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2019–2022 | 74 | 122 | 42 | 129 | 378 | — | — | 745 |
| 2023 | 74 | 122 | 42 | 129 | 314 | — | — | 681 |
| 2024 | 74 | 122 | 42 | 129 | 297 | 241 | 226 | 1 131 |
| 2025 | 74 | 122 | 42 | 129 | 265 | 267 | 270 | 1 169 |
| 2026 | 74 | 122 | 42 | 129 | 303 | 327 | 357 | 1 354 |

- **Ninguna municipalidad cambia de clasificación desde 2019** (1 449 municipalidades distintas). La clasificación queda como atributo fijo. Las 1 891 − 1 449 municipalidades que nunca aparecen llevaban **"Sin clasificación"** (D-008); desde D-017 toman su clase de la lista del MEF (`mef_clasificacion`, notebook `04c`).
- **El universo cambia cada año.** F y G entran en 2024. El KPI de auditoría A.1 debe medir la cobertura del SISMEPRE contra este universo, no contra las 1 891 municipalidades.

### 4. ESAT: qué versión usar

Cada aplicación informa el año en curso y varios anteriores, así que **el mismo año del dato aparece varias veces**, con valores distintos. Se fija una versión por medida (*t* = año del dato):

| Medida | Versión | Motivo |
| --- | --- | --- |
| Emisión inicial (3A) | Aplicación *t*, periodo 1 | Es la emisión con la que arranca el año |
| Recaudación (3B) | Aplicación *t*: meses 1–12, sumando los periodos 1 y 2 | Es la versión mensual de todos los años |
| Saldo al cierre (3C) | Aplicación *t + 1*, periodo 1 | Se informa después del cierre del año |
| Emisión final (3D) | Aplicación *t*, el periodo más reciente | Solo existe desde 2023 |

**Hallazgos:**
- **2020 sí tiene dato.** La aplicación 2021 informa 2020 como total anual (mes 13), para 644 municipalidades. Se corrige la limitación "el ESAT no tiene 2020" del documento de KPIs.
- **La recaudación de un año viene partida.** El periodo 1 trae enero–abril (o mayo) y el periodo 2, el resto. No todas las municipalidades informan los dos periodos. Solo cuenta como **año completo** si están los 12 meses:

  | Año | 2021 | 2022 | 2023 | 2024 | 2025 |
  | --- | --- | --- | --- | --- | --- |
  | Municipalidades | 644 | 485 | 606 | 883 | 910 |
  | Con año completo | 100 % | 64,5 % | 80,7 % | 80,0 % | 73,5 % |

  Los KPIs de cobranza (4.1) y recuperación de deuda (4.2) usan solo las municipalidades con año completo.
- **El saldo de 2025 que informa la aplicación 2025, periodo 2, supera los S/ 6 000 millones.** Los demás años rondan los S/ 1 000 millones, así que es un valor atípico. La regla elegida lo evita: el saldo de 2025 se toma de la aplicación 2026, periodo 1 (S/ 983 millones).

### 5. Cuestionario

**Las preguntas cambian de número y de `PREGUNTA_ID` cada año.** Por ejemplo, el procedimiento de fiscalización es el id 43 en 2022, 55 en 2023, 56 en 2024, 63 en 2025 y 60 en 2026. El mapeo fija el id de cada variable en cada año, y el notebook comprueba que existe y muestra su texto. Se encontraron las 12 variables en todos los años que se usan. `pago_internet` no existe en 2026 y `valores_emitidos_cantidad` no existe en 2022.

**Dos referencias de tiempo:**
- **Presente:** la situación al responder (¿tiene área de catastro?, ¿usa el catastro?). Año del dato = año de aplicación.
- **Anterior:** lo que pasó en el año cerrado (predios fiscalizados, deuda generada, valores emitidos). Año del dato = año de aplicación − 1. La aplicación 2022 no se usa para estas variables: daría el año 2021, fuera del rango de los KPIs. En 2023, la deuda por fiscalización no dice el año; se asume el anterior y queda con **confianza baja**.

**Cómo se guarda la respuesta:**
- **Sí / no:** `RESPUESTA_TEXTO` = `S` o `N`.
- **Números:** la columna depende del tipo de la pregunta en el catálogo (1 → `RESPUESTA_ENTERO`, 11 → `RESPUESTA_DECIMAL`). El mismo monto cambia de columna entre años.

**Variables:**

Cada variable lleva en el mapeo los KPIs que la usan (`kpis`). Solo se mapea lo que usa algún KPI.

| Grupo | Variables | KPIs |
| --- | --- | --- |
| Organización | `personal_atm` | A.3 |
| Catastro | `tiene_area_catastro`, `plan_catastral`, `usa_catastro` | 3.5 (y `usa_catastro` en 2.2 y 2.3) |
| Cobranza | `indicador_morosidad`, `segmenta_deuda`, `estrategia_cobranza` | 2.2 · 2.3 |
| Cobranza | `valores_emitidos_cantidad` | 4.4 |
| Fiscalización | `proc_fiscalizacion` | 2.2 · 2.3 |
| Fiscalización | `predios_fiscalizados`, `deuda_fiscalizacion` | contexto D3 · 3.1 · 3.2 · 3.3 |
| Digitalización | `pago_internet` (no existe en 2026) | 2.2 · 2.3 |

**Revisión frente a los KPIs (decisiones):**
- **Se quitaron tres variables sin KPI:**
  - `tiene_area_coactiva`: el 4.2 usa la del RENAMU;
  - `sistema_rentas`: el 6.3 usa `P16_5` del RENAMU;
  - `valores_emitidos_monto`: solo estaba en una frase de la lectura del 4.4, que se retiró.
- **Se conserva la emisión final (3D):** explica en el A.4 la cobranza mayor al 100 % de la emisión inicial.
- **Meta del predial:** es la lista oficial de `entidad_estado` (1 131 municipalidades en 2024), no "tener emisión en el ESAT" (656). Los cortes por meta de `KPIs_dashboards.md` quedan por recalcular.
- **También se corrigió en `KPIs_dashboards.md`:**
  - el ESAT sí tiene 2020 (lo informa la aplicación 2021);
  - los KPIs 4.1 y 4.2 usan solo las municipalidades con los 12 meses de cobranza.

**Otros hallazgos:**
- En 2022–2023 hay pares municipalidad × pregunta con **dos filas** (150 y 92). Se toma una y se registra.
- **Valores atípicos.** En 2026 una municipalidad declara 42 000 personas en su administración tributaria, cuando la mediana es 3. Se registra y no se corrige.

### 6. Para Silver (`04b`)

| Tabla | Una fila por | Contenido |
| --- | --- | --- |
| `sismepre_entidad` | municipalidad × año de aplicación | `sec_ejec`, `ubigeo` (puente desde el SIAF), clasificación. Estar en la tabla = tener meta del predial ese año |
| `sismepre_esat` | municipalidad × año del dato | emisión, recaudación del año y de años anteriores, saldo al cierre, emisión final, meses informados, año completo, versión usada; y, sin KPI hoy, los arbitrios (4B emisión por tipo, 4C recaudación) |
| `sismepre_cuestionario` | municipalidad × año del dato × variable (formato largo) | valor (texto o número), `con_kpi`, código y texto de la pregunta, referencia, aplicación de origen, confianza. Entran también las preguntas sin KPI, salvo el texto libre |

- **Cruce con las demás fuentes:** `ubigeo` + año del dato.
- **Trazabilidad:** las mismas 6 columnas del SIAF y el RENAMU.
- **Reglas de calidad:**
  - `SLV-F2-001`: las filas dañadas van a cuarentena;
  - `SLV-F2-002`: una clasificación por municipalidad;
  - `SLV-F2-003`: todo `SEC_EJEC` existe en el SIAF;
  - `SLV-F2-004`: todo formulario está en el catálogo;
  - se registran las respuestas duplicadas y los años incompletos;
  - `SLV-TODAS-001`: no pasan datos personales.

**Arbitrios y formularios vacíos (4.4, decisión 2026-12-09):** lo que solo no tiene KPI se conserva; se descarta solo lo repetido o lo que no trae datos.
- **3E, 4A, 4D y 4E vienen vacíos en los datos abiertos:** solo la llave, todos los montos en cero.
- **4B (emisión de arbitrios) trae datos desde la aplicación 2024.** Reutiliza columnas del predial. Cada una es un tipo de arbitrio, verificado contra el SIAF en tres municipalidades de Lima:
  - `MON_RECAUDACTUAL_ORDIN` = limpieza;
  - `MON_RECAUDACTUAL_COAC` = parques;
  - `MON_RECAUDANTER_ORDI` = serenazgo.
- **4C (recaudación mensual de arbitrios) solo trae 2024 completo y enero–abril de 2025.** Desde la aplicación 2025, periodo 2, viene vacío.

**Mapeo:** `data/silver/sismepre_mapeo.yaml` es la fuente única de formularios, columnas, reglas de versión e ids de preguntas. `04a` lo verifica y `04b` lo usa.

---

## 04b — SISMEPRE: tablas `sismepre_entidad`, `sismepre_esat` y `sismepre_cuestionario`

**Flujo:** igual que en el 05b:
1. se cargan todas las filas tal cual;
2. se revisa qué trae cada columna;
3. se limpia paso a paso, mostrando qué cambia;
4. se arman las tablas, se aplican las reglas de calidad, se escribe en Parquet, se cuadra y se anota en la bitácora.

Corre en unos 35 segundos.

**Diferencia con el RENAMU:** aquí las tablas Silver **juntan varias filas de Bronze**: suman meses, eligen una versión de cada año y pasan de una fila por pregunta a una por variable. Por eso las reglas críticas se aplican **por fila, antes del armado** (parte 4). Las demás se aplican al final (parte 6).

### 1. Carga cruda
- **Qué entra:** 5 archivos.
  - `entidad_estado`: 20 391 filas;
  - `esat_estadistica_atm`: 149 546;
  - `respuestas`: 322 675;
  - los catálogos `formulario` y `preguntas`.

  Las filas coinciden con el manifest de Bronze.
- **Columnas:** solo las que se usan. **No se cargan** `CORREO`, `USUARIO_ENVIO_ID`, las fechas de envío ni los nombres de departamento, provincia y distrito.
- **Filas dañadas:** `respuestas` se lee completa antes de elegir columnas. Si no, Spark solo revisa las columnas elegidas y no detecta las filas dañadas.

### 2. Diagnóstico inicial (antes de limpiar)

| Hallazgo | Dónde | Cuántos |
| --- | --- | --- |
| Todo llega como texto (`string`) | todas las columnas | — |
| Filas dañadas (comillas sin escapar) | `respuestas`, aplicaciones 2025–2026 | 9 |
| Celdas con un espacio solo (`' '`) | `RESPUESTA_TEXTO` | 2 |
| Textos con espacios sobrantes | `RESPUESTA_TEXTO`, casi todo texto libre | 1 126 |
| Nulos en llaves, valores no numéricos o negativos | — | 0 |
| Misma pregunta respondida dos veces | `respuestas` 2022 (150 pares) y 2023 (92) | 242 pares; 68 con valor distinto |
| Fuera de alcance | aplicaciones 2017–2019, años fuera de 2020–2026, texto libre | ver paso 3.4 |

**En el ESAT no hay celdas vacías:** un formulario deja en **0** las columnas que no usa. Por eso cada medida se toma solo de su formulario.

### 3. Limpieza por fila

| Paso | Qué hace | Resultado |
| --- | --- | --- |
| 3.1 | Espacios sobrantes y vacíos a nulos | 1 139 valores (sin ejemplos en pantalla: es texto libre) |
| 3.2 | **Tipado:** muestra la tabla de tipos antes y después; años, periodos, meses e ids a `int`, cantidades a `bigint`, montos a `double`; `SEC_EJEC` y textos siguen como texto. Usa `try_cast` | 9 no convertidos: las 9 filas dañadas |
| 3.3 | **Nulos tras el tipado**, con un aviso por columna (llave: debe estar completa; valor: puede faltar) | Llaves sin nulos |
| 3.4 | **Alcance:** marca lo que queda fuera del período o es texto libre. Las preguntas sin KPI y los arbitrios **sí entran** | Fuera de alcance: entidad 8 779, ESAT 25 553, respuestas 36 845 (36 836 sin las dañadas) |
| 3.5 | **`ubigeo`** desde el Silver del SIAF (`sec_ejec` → `ubigeo`, 1 894 sin ambigüedad) | Todas las municipalidades del SISMEPRE lo encuentran |

### 4. Cuarentena (reglas críticas por fila)

| Regla | Qué verifica | Resultado |
| --- | --- | --- |
| `SLV-F2-001` | Fila legible | 9 filas de `respuestas` a cuarentena |
| `SLV-F2-009` | Llave completa y numérica (regla nueva) | 0 |
| `SLV-F2-003` | `SEC_EJEC` existe en el SIAF | 0 |

### 5. Armado de las tablas

- **`sismepre_entidad`:** el último periodo de cada año; universo de 745 (2020–2022), 681, 1 131, 1 169 y 1 354 municipalidades.
- **`sismepre_esat`:** la versión aprobada en 04a, con prioridades:

  | Medida | Versión | Si falta |
  | --- | --- | --- |
  | Emisión | aplicación *t*, periodo 1 | aplicación *t + 1*, periodo 1 |
  | Recaudación | suma de los meses de la aplicación *t* | 2020: total anual de la aplicación 2021 |
  | Saldo | aplicación *t + 1*, periodo 1 | — |
  | Emisión final | aplicación *t*, último periodo | — |
  | Arbitrios: emisión (4B) | igual que la emisión | igual |
  | Arbitrios: recaudación (4C) | igual que la recaudación (si un mes viene en dos periodos, el más reciente) | — |

  Cada fila lleva la versión usada (`version_*`), `meses_informados`, `anio_completo` y `arbitrio_meses_informados`.
  Los bloques aplicación × periodo de un formulario **sin ningún valor** se descartan como *formulario sin valores* (25 962 filas). Entre ellos está el 3D de 2026, periodo 2: 16 filas en cero, porque el año no ha cerrado.
- **`sismepre_cuestionario`:** formato largo (municipalidad × año del dato × variable):
  - en las respuestas repetidas se usa la de mayor `RESPUESTA_ID`;
  - **el número se toma de la columna que indica el tipo de la pregunta**, porque el mismo monto cambia de columna entre años;
  - una variable con varias preguntas (deuda por fiscalización en 2026) se suma;
  - **las preguntas sin KPI** entran con `con_kpi = false`, `variable = pregunta_<id>`, el texto de la pregunta y el valor según su tipo en el catálogo (entero, monto, fecha, sí/no, casilla u opción). No se verificó a qué año se refieren: llevan `referencia = sin verificar` y el año de aplicación.

- **5.4 Tablas normalizadas:** antes de las reglas se muestra cómo quedan las tres tablas:
  - sus columnas con tipo y nulos (los nulos del ESAT son datos que no existen: la emisión final antes de 2023, el saldo de 2026);
  - qué pasó con cada fila de Bronze, por destino y motivo;
  - el registro de cambios de todos los pasos;
  - un ejemplo (Municipalidad de Lima, `150101`) en las tres tablas.

  Lo único que se pierde de verdad son las 9 filas dañadas que van a cuarentena. Lo demás es otra versión del mismo dato, un formulario sin valores, un año fuera del período o texto libre.

Sobre la emisión de respaldo: el 04a mostró que la aplicación *t + 1* repite la emisión del año *t* casi igual. La recaudación anual que trae la aplicación *t + 1* (mes 13) **no** coincide con la suma de los meses (difiere en más del 5 % en una de cada cuatro municipalidades), así que no se usa como respaldo.

### 6. Reglas de calidad

| Regla | Qué verifica | Acción | Resultado |
| --- | --- | --- | --- |
| `SLV-F2-002` | Una clasificación por municipalidad | Registrar | 0 de 1 449 |
| `SLV-F2-004` | Formulario en el catálogo (aplicaciones 2021–2026) | Registrar | 0 |
| `SLV-F2-005` | Una respuesta por pregunta (nueva) | Registrar | 223 filas (30 en variables con KPI) |
| `SLV-F2-006` | Recaudación con 12 meses (nueva) | Registrar | 1 346 (639 son de 2026, año parcial) |
| `SLV-F2-007` | Atípicos (nueva). ESAT: saldo o emisión final > 10 × emisión **y** > S/ 1 millón. Cuestionario (solo variables con KPI): > 100 × la mediana | Registrar | 18 ESAT + 39 cuestionario |
| `SLV-F2-008` | Valores válidos (nueva) | Registrar | 0 |
| `SLV-TODAS-001` | Sin columnas de datos personales | Detener | OK |
| `SLV-TODAS-002` | Cada fila de Bronze termina en un destino, y los montos no cambian | Detener | OK |

- **Destinos de cada fila de Bronze:** `silver`, `descartada` (otra versión, otro periodo o respuesta repetida), `cuarentena` o `fuera_de_alcance`. El cuadre suma los cuatro por tabla de origen.
- **Por qué hay un piso de S/ 1 millón:** sin él, la regla marcaba sobre todo municipalidades con emisión casi 0. Con el piso quedan los casos reales, como 3 emisiones finales de 2025 unas 100 veces mayores que la emisión, probablemente errores de digitación.

### 7–9. Escritura, bitácora y resumen

| Origen | Carga cruda | Usadas | Descartadas | Cuarentena | Fuera de alcance |
| --- | --- | --- | --- | --- | --- |
| `entidad_estado` | 20 391 | 6 570 | 5 042 (otro periodo del mismo año) | 0 | 8 779 (aplicaciones antes de 2020) |
| `esat_estadistica_atm` | 149 546 | 68 905 | 55 088: 29 126 (otra versión del mismo año) + 25 962 (formulario sin valores: 3E, 4A, 4D, 4E y el 4C desde 2025-p2) | 0 | 25 553 (aplicaciones 2017–2019 y años fuera de 2020–2026) |
| `respuestas` | 322 675 | 285 607 | 223 (respuestas repetidas) | 9 (filas dañadas) | 36 836 (texto libre, por privacidad) |

- **Silver:**
  - `sismepre_entidad`: 6 570 filas, por `anio`;
  - `sismepre_esat`: 5 366 filas y 37 columnas (con los arbitrios), por `anio_dato`;
  - `sismepre_cuestionario`: 285 047 filas, por `anio_dato`: 35 013 de las 12 variables con KPI y 250 034 de preguntas sin KPI (2022–2026).

  Se vuelven a leer y se verifica el conteo.
- **Cuarentena:** `data/quarantine/sismepre/`, con 9 filas. Guarda la tabla, el número de fila, la regla y el motivo, **sin el texto de la fila**: es texto libre de la municipalidad.
- **Bitácora:** una línea con tres bloques `volumenes` (capa `silver`, fuente `F2`). Además de las filas, cada bloque trae las usadas, descartadas, en cuarentena y fuera de alcance.
- **Auditoría:** las tres tablas aparecen debajo de Bronze F2 en `data/auditoria/volumenes.parquet`.

**Para Gold:**
- **Clasificación:** es fija por municipalidad. La que no está en `sismepre_entidad` la toma de `mef_clasificacion` (D-017).

### 04c · Clasificación municipal del MEF (`mef_clasificacion`)
- **Origen:** 7 PDF del MEF (F4), uno por tipo A–G, registrados en Bronze por `01b_bronze_manual`. Se leen con `pdfplumber`; el tipo sale del archivo (C y D no traen la columna).
- **Resultado:** 1 891 filas, una por municipalidad: A 74 · B 122 · C 42 · D 129 · E 378 · F 509 · G 637.
- **Reglas:** SLV-F4-001 (7 archivos, N° correlativo, ubigeo válido y único, clase de la fila = tipo del archivo) OK; SLV-F4-002 (coincide con el SISMEPRE en las 6 570 municipalidad × año de 2020–2026) OK, 0 diferencias.
- **Aporte:** 442 municipalidades que el SISMEPRE no clasifica (nunca estuvieron en la meta del predial): 173 F y 269 G.
- **Cobranza:** los KPIs de cobranza (4.1, 4.2) usan solo `anio_completo = true`.
- **Cuestionario:** Gold lee solo `con_kpi = true`. Las columnas `arbitrio_*` del ESAT no pasan a `fact_esat` mientras no haya un KPI que las use.
- **Cruces:** con el SIAF y el RENAMU por `ubigeo` + año del dato.
- **Alertas:** las filas con `_alertas` se revisan en el dashboard de auditoría.

---

## 05a — RENAMU: con qué nos quedamos

**Criterio:** el objetivo es la toma de decisiones sobre el **presupuesto y la ejecución de ingresos** municipales. El SIAF es la fuente principal. Del RENAMU nos quedamos solo con lo que usan los KPIs (`metricas/KPIs_dashboards.md`).

### 1. Estructura de los diccionarios

Las 7 ediciones 2020–2026 tienen la misma estructura: variables globales, 5 módulos y 19 secciones.

| Módulo | Secciones |
| --- | --- |
| — | Definición de variables globales |
| I | Datos generales de la municipalidad |
| II | Equipamiento y TIC |
| III | Recursos humanos |
| IV | Planificación municipal · Gestión de administración tributaria · Licencias · Desarrollo urbano y/o rural |
| V | Saneamiento ambiental · Educación, cultura y deporte · Servicios sociales · DEMUNA · Salud · Seguridad ciudadana · Gestión del riesgo · Desarrollo económico local · Medio ambiente · Participación vecinal · **Finanzas municipales** |

**Lectura del PDF.** Cada código que aparece en el texto del diccionario cuenta como un campo y se asigna al último título de sección visto. La primera versión solo tomaba los códigos seguidos de texto en la misma línea, así que perdía los que van solos (`P16_2`), los pegados a la descripción (`Tipo de VíaP04_1`, `informanteVFI`) y los que tienen letra después del número (`P11A_1`). Contaba unos 760–865 campos por edición. Ahora el PDF y el CSV coinciden:

| Edición | Campos en el PDF | Columnas en el CSV | En los dos |
| --- | --- | --- | --- |
| 2020 | 1 387 | 1 369 | 1 363 |
| 2021 | 1 300 | 1 300 | 1 299 |
| 2022 | 1 369 | 1 368 | 1 367 |
| 2023 | 1 381 | 1 383 | 1 380 |
| 2024 | 1 386 | 1 388 | 1 385 |
| 2025 | 1 387 | 1 388 | 1 385 |
| 2026 | 1 395 | 1 397 | 1 394 |

- **Diferencias que quedan:** el PDF escribe `P18_P` y el CSV, `P18_PORTAL`. Desde 2023, el CSV trae `C97_2_2_3_10` y `_11`, que no figuran en el PDF. En 2020, el PDF lista los datos de contacto (`P03`–`P10`), que están en `CDIR.csv`, y ese archivo no se usa.
- **Títulos que faltan en el PDF:** en 2020 no está *DEMUNA* (`P64`), y en 2021 faltan *Gestión de administración tributaria* (`P32`, `P33`) y *Licencias* (`P34`). Se asignan a su sección, igual que en las demás ediciones.
- **Cambios reales del cuestionario, no errores de lectura:** en 2021, *Educación* tiene 36 campos frente a ~100 en las demás ediciones (no trae `P51`–`P57`). En 2020, *Gestión del riesgo* tiene 88 frente a 49. En 2026, *Salud* tiene 30 frente a 51 (sale `P66`).
- **Ojo:** *Canales de atención* (`P30`) y *Modalidades de pago* (`P31`) están en *Planificación municipal*, no en *Gestión de administración tributaria*. Esa sección empieza en `P32`.

### 2. Códigos que usan los KPIs (edición 2025, año del dato 2024)

Los códigos salen de `data/silver/renamu_mapeo.yaml`. Cada uno cumple un **papel**:
- **Variable:** el dato que usa el KPI.
- **Filtro:** la pregunta que decide si la variable se responde. Explica sus vacíos y no pasa a Silver.

| Módulo · sección | Código | Papel | Definición (PDF) | Valores | Referencia | Variable Silver · KPIs |
| --- | --- | --- | --- | --- | --- | --- |
| Variables globales | `Ubigeo` | llave | Ubigeo | 6 dígitos | — | `ubigeo` · cruce con SIAF y SISMEPRE |
| Variables globales | `Tipomuni` | variable | Tipo de municipalidad | 1 provincial · 2 distrital · 3 centro poblado | — | `tipo_municipalidad` · filtro D6 · 6.3 |
| II · Equipamiento y TIC | `P16_5` | variable | Sistema del Estado que usa: Sistema de Recaudación Tributaria Municipal (SRTM) | 0 no · 5 sí | situación 2025 | `usa_srtm` · 6.3 |
| III · Recursos humanos | `P19` | filtro | ¿La municipalidad tiene personal? | 1 sí · 2 no | — | de `personal_planilla` |
| III · Recursos humanos | `P19D_T` | variable | Total de personal al 31 de diciembre de 2024 (D.L. 276, D.L. 728 y CAS) | número | 31 dic 2024 | `personal_planilla` · 1.2 · contexto D6 |
| III · Recursos humanos | `P19A` | filtro | ¿Tiene personal de locación / orden de servicios? | 1 sí · 2 no | — | de `personal_locacion` |
| III · Recursos humanos | `P19A_1_T` | variable | Personal de locación / orden de servicios al 31 de diciembre de 2024: total | número | 31 dic 2024 | `personal_locacion` · 1.2 · contexto D6 |
| IV · Planificación municipal | `P30_7` | variable | Canales de atención al ciudadano: mesa de partes virtual | 0 no · 7 sí | situación 2025 | `mesa_partes_virtual` · 6.1 · 6.2 |
| IV · Planificación municipal | `P31_3` | variable | Modalidades de pago: página web de la municipalidad (pago en línea) | 0 no · 3 sí | situación 2025 | `pago_web` · 4.1 · 6.1 · 6.2 |
| IV · Planificación municipal | `P31_6` | variable | Modalidades de pago: aplicativo móvil / billetera digital (Yape, Plin…) | 0 no · 6 sí | situación 2025 | `pago_billetera` · 6.1 |
| IV · Gestión de administración tributaria | `P32` | filtro | ¿Tiene personal exclusivo del área de administración tributaria? | 1 sí · 2 no | — | de `personal_rentas` |
| IV · Gestión de administración tributaria | `P32_1_T` | variable | Personal exclusivo del área al 31 de diciembre de 2024: total | número | 31 dic 2024 | `personal_rentas` · 2.1 · 2.2 · 3.1 · 3.4 · 4.4 · A.3 |
| IV · Gestión de administración tributaria | `P33A` | variable | ¿Tiene un área de ejecución coactiva? | 1 sí, depende de rentas · 2 sí, no depende · 3 no tiene | situación 2025 | `area_coactiva` · 4.2 |
| IV · Desarrollo urbano y/o rural | `P35_1` … `P35_11` | filtro | ¿Otorgó licencias de edificación para…? (11 tipos) | 1 sí · 2 no | — | de `licencias_edificacion` |
| IV · Desarrollo urbano y/o rural | `P35A_1` … `P35A_11` | variable | Licencias de edificación por tipo: número (viviendas unifamiliares, multifamiliares, uso mixto, restaurantes, centros comerciales, campos feriales, hospedaje, fábricas, locales del Estado, terminales y otro) | número | año 2024 | `licencias_edificacion` (suma) · 6.4 |
| IV · Desarrollo urbano y/o rural | `P36` | filtro | ¿Realizó verificaciones técnicas a las obras con licencia? | 1 sí · 2 no | — | de `obras_verificadas` |
| IV · Desarrollo urbano y/o rural | `P36_2` | variable | Obras con verificación técnica: número | número | año 2024 | `obras_verificadas` · 6.4 |
| V · Saneamiento ambiental | `P40_1` | filtro | Frecuencia de recojo de residuos sólidos | 1–4 frecuencia · 5 no realizó recojo | — | de `residuos_kg_dia` y `relleno_sanitario` |
| V · Saneamiento ambiental | `P41_1` | variable | Cantidad promedio diaria de residuos sólidos recogidos, en kilogramos | número | año 2024 | `residuos_kg_dia` · 5.1 · 5.4 |
| V · Saneamiento ambiental | `P44_1` | variable | Destino final de los residuos recolectados: relleno sanitario | 1 sí · 2 no | año 2024 | `relleno_sanitario` · 5.2 |
| V · Seguridad ciudadana | `P69_1` | variable y filtro | ¿Brindó el servicio de serenazgo al 31 de diciembre de 2024? | 1 sí · 2 no | 31 dic 2024 | `serenazgo` · 5.1 · 5.2 |
| V · Seguridad ciudadana | `P69_1_T` | variable | Efectivos de serenazgo al 31 de diciembre de 2024: total | número | 31 dic 2024 | `serenos` · 5.3 |
| V · Áreas verdes | `P50A` … `P50F` | variable | ¿Conservó áreas verdes en espacios públicos? (plazas, parques, parques zonales, jardines y óvalos, bermas, alamedas) | 1 sí · 2 no | año 2024 | `areas_verdes` (sí si alguna es sí) · 5.1 · 5.2 |
| V · Medio ambiente | `P96` | variable | ¿Tiene oficina o unidad ambiental? | 1 sí · 2 no tiene | situación 2025 | `oficina_ambiental` · ningún KPI desde 2026-12-11 (antes 5.2) |
| V · Finanzas municipales | `C96_1` | variable | I. Ingresos corrientes ejecutados | soles | año 2024 | `ing_corrientes` · auditoría (frente al SIAF) |
| V · Finanzas municipales | `C97_1` | variable | I. Gastos corrientes ejecutados | soles | año 2024 | `gas_corrientes` · 1.2 |

**Cuenta:** **50 códigos**: 34 de variables y 16 filtros, más `Ubigeo`. Por módulo: variables globales 1 · II 1 · III 4 · IV 30 (planificación 3, gestión tributaria 3, desarrollo urbano 24) · V 14 (saneamiento 3, áreas verdes 6, seguridad ciudadana 2, medio ambiente 1, finanzas 2). En Silver quedan **19 variables** (`tipo_municipalidad` + 18), porque las 11 licencias se suman en una.

**Fechas de referencia.** La edición *N* se asigna al año del dato *N − 1*:
- **Año 2024:** flujos del año anterior a la edición. Se asignan directo.
- **31 dic 2024:** conteos al cierre del año del dato. La misma pregunta trae un segundo conteo al 31 de marzo de 2025 (`P19M_T`, `P19A_2_T`, `P32_2_T`, `P69_2(_T)`), que **no se usa**: cae en el año siguiente.
- **Situación 2025:** lo que la municipalidad tiene al levantar la encuesta, a inicios de 2025. No hay versión al 31 de diciembre, así que se asigna a 2024 suponiendo que ya existía al cierre. Es una limitación.

**Decisiones sobre los KPIs:**
- **Canales digitales (6.1, 6.2):** la billetera (`P31_6`) solo existe desde la edición 2024 (año 2023). El conteo de canales del 6.2 se hace sobre los **2 comparables** (mesa de partes virtual + pago web). En el 6.1, la billetera aparece como "No se preguntó" en 2020–2022.
- **Verificación de obras (6.4):** el denominador pasa a ser la suma de licencias otorgadas (`P35A_*`). `P36_1` (obras con licencia) solo lo responden las que verificaron, y deja fuera a las que dieron licencias sin verificar ninguna (281 municipalidades y 10 571 licencias en 2024).
- **Personal (1.2, contexto D6):** planilla (`P19D_T`) y locación (`P19A_1_T`) van por separado, con un selector planilla / planilla + locación. En 2024, la locación es el 42 % del personal.
- **Los `VFI_*` (municipalidad informante) no se usan.** Valen 1 en casi todas las filas, y los vacíos los explican los filtros (sección 5).

### 3. Elección

Cada edición tiene **1 300–1 400 columnas** y unas 1 875–1 892 municipalidades. Los códigos **cambian de una edición a otra**: por ejemplo, el cuadro de ingresos se llama `P103`, `P113`, `P118`, `C115`, `C119`, `C100` y `C96` según el año. Armonizar todo sería muy costoso y poco útil. Se conserva solo lo que usan el cruce y los KPIs, en las ediciones **2021–2026** (años del dato 2020–2025):

| Qué | Por qué |
| --- | --- |
| **Variables globales** (`Ubigeo`, `Tipomuni`) | `Ubigeo` es la conexión con el SIAF y el SISMEPRE; `Tipomuni` segmenta (provincial o distrital) |
| **Las variables de los KPIs** (sección 2) | Son las dimensiones que cruzan las tasas del SIAF |
| **Finanzas: solo `C97_1` y `C96_1`** | `C97_1` (gastos corrientes) es el denominador del KPI 1.2, y el SIAF solo trae ingresos. `C96_1` (ingresos corrientes) sirve de control frente al SIAF |

- **Se descarta el resto de las finanzas.** El total de ingresos del RENAMU coincide con la recaudación del SIAF (±0,5 %), porque el INEI prellena el cuadro con datos del MEF (ver el hallazgo de abajo). Ningún KPI usa la serie 2009–2019 ni los demás totales. El mapeo 2009–2026 que había se verificó antes de retirarlo: el total cuadraba con la suma de sus categorías en el 100 % de las municipalidades, salvo redondeos de hasta S/ 3 en 2017 y una municipalidad en 2026.
- **Lo que se descarta además:** el directorio (datos de contacto) y el resto de cada sección: el inventario, el personal por régimen, los instrumentos de gestión, las licencias de funcionamiento y el resto de los servicios públicos locales. Ningún KPI los usa.
- **Municipalidades por edición:** son las que existen al levantar la encuesta, no las del año del dato. La edición 2026 suma una nueva: Santa Rosa de Loreto (`160405`), que declara finanzas de 2025 pero no tiene personal al 31 de diciembre de 2025.
- **Hallazgo previo (análisis de `renamu_finanzas`):** el total declarado coincide con la recaudación municipal del SIAF (±0,5 %) en todos los años; la excepción es 2025 (+2,9 %). El separador decimal es coma en casi todas las ediciones y punto en 2023–2024, sin separador de miles.

### 4. Los códigos en las ediciones 2021–2026

Para cada código y cada edición se revisa si está en el PDF y en el CSV del archivo que indica el mapeo:
- **49 de 50 códigos** están en el PDF y en el CSV de todas las ediciones en que se preguntan.
- **`P31_6`** (billetera) existe desde la edición 2024: es esperado (`desde: 2024`).
- **`P19`** (filtro "¿tiene personal?") no existe en 2021–2022. Esos años `P19D_T` no tiene vacíos, así que no hace falta.

Las descripciones cambian en 6 códigos (sin contar los años). Son cambios de redacción, no de significado:

| Código | Cambio |
| --- | --- |
| `P30_7` | "Atención por mesa de partes virtual" (2021–2022) → "Mesa de partes virtual" |
| `P31_6` | "Aplicativo móvil" (2024–2025) → "Billetera digital" (2026) |
| `P40_1`, `P41_1` | Sale "(basura)" en 2026 |
| `P19A`, `P19A_1_T` | "Locación de servicios" (2021–2024) → "Locación / orden de servicios" (2025–2026). Es el único posible cambio de alcance, pero el total no salta (143 389 en 2023 y 140 765 en 2024), así que la serie es comparable |

### 5. Valores y vacíos

**Codificación:** todas las respuestas están dentro de lo que define el mapeo. "0: Pase" (2021) equivale a "0: No", y "1: Si" / "1: Tiene" equivalen a sí. La única excepción son 3 municipalidades de 2025 que declaran **ingresos corrientes negativos**: Yanaoca (`080501`), Vilca (`090116`) y Montero (`200205`). Se conservan y se marcan con una alerta.

**Vacíos:** todos los explica su pregunta filtro (0 sin explicar), salvo **una** municipalidad de 2023 que no informó el cuadro de finanzas.

| Vacío en | Lo explica | Valor en Silver |
| --- | --- | --- |
| `P19D_T`, `P19A_1_T`, `P32_1_T`, `P36_2`, `P69_1_T` | Su filtro (`P19`, `P19A`, `P32`, `P36`, `P69_1`) = 2 | 0 |
| `P35A_i` | `P35_i` = 2. En 2023, además, 954 municipalidades saltan el bloque completo | 0 |
| `P41_1`, `P44_1` | `P40_1` = 5 (no realizó recojo) | 0 kg · no |
| `P31_3`, `P31_6` (16–27 por año en 2023–2025) | Según la nota del PDF, la municipalidad no tiene modalidades de pago | no |
| `C96_1`, `C97_1` (1 en 2023) | No informó el cuadro | nulo |

Se cuentan como vacío el texto vacío, el espacio (2023) y `#¡NULO!` (2025–2026).

### 6. El mapeo para Silver (`05b`)

`data/silver/renamu_mapeo.yaml` define la tabla **`renamu_municipal`**: una fila por municipalidad y edición, 2021–2026.
- **Estructura:** como ningún código cambia entre ediciones, el mapeo no los repite por edición. Hay una lista de variables con su código, tipo, filtro, referencia y KPIs, y un `desde` para la billetera. Las ediciones solo indican el año del dato y el archivo.
- **Tipos y reglas:**
  - `opcion` (sí = número de la opción; 0 o vacío = no);
  - `sino` (`si` / `"no"`; vacío con el filtro en no = no);
  - `conteo` (vacío con el filtro en no = 0; varios códigos se suman);
  - `monto` (vacío = nulo).
  - En YAML, la clave `"no"` va entre comillas: sin ellas se lee como `false`.
- **Llaves:** `ubigeo`, `edicion`, `anio_dato` y `tipo_municipalidad`.
- **Variables:** `usa_srtm`, `personal_planilla`, `personal_locacion`, `mesa_partes_virtual`, `pago_web`, `pago_billetera`, `personal_rentas`, `area_coactiva`, `licencias_edificacion`, `obras_verificadas`, `residuos_kg_dia`, `relleno_sanitario`, `serenazgo`, `serenos`, `areas_verdes`, `oficina_ambiental`, `ing_corrientes` y `gas_corrientes`.
- **Trazabilidad:** `_run_id`, `_fecha_proceso_utc`, `_fuente`, `_archivo_origen`, `_sha256_origen` y `_fecha_descarga`.
- **Reglas de calidad para `05b`:** un vacío con el filtro en "sí" es un dato faltante (se marca, no se rellena). Un monto negativo genera una alerta.
- **Pendiente:** `05b` todavía construye la tabla anterior (`renamu_finanzas`) con el formato viejo del mapeo. Hay que rehacerlo con este.

### Extra: los mismos códigos antes de 2021 (revisión rápida, sin verificar valores)

Fuera del rango de los KPIs. Se buscaron los conceptos principales en los diccionarios 2017–2020, por texto, sin revisar valores ni vacíos:
- **Edición 2020 (año 2019): casi igual a 2021.** Tienen el mismo código `P16_5`, `P19D_T`, `P19A_1_T`, `P31_3`, `P32_1_T`, `P35A_*`, `P36_2`, `P41_1`, `P44_1`, `P69_1`, `P69_1_T`, `P96`, `C96_1` y `C97_1`.
  - No existen `P30_7` (mesa de partes virtual: la opción aparece en 2021) ni `P33A`: el área coactiva se pregunta con otra estructura (`P33_1` … `P33_3`).
  - El PDF de 2020 no describe `P69_1_T`, aunque el CSV lo trae: habría que confirmar su significado.
- **Ediciones 2017–2019: los códigos se corren de número cada año.** Por ejemplo:
  - área coactiva: `P37` (2017), `P34` (2018), `P33` (2019);
  - pago en línea: `P35_3`, `P32_3`, `P31_3`;
  - serenazgo: `P74`, `P71`, `P69`;
  - sistema del MEF: `P18_6`, `P17_6`, `P17_5`;
  - personal: `P21`, `P20D_T`, `P20D_T`;
  - gastos corrientes: `C116_1`, `C120_1`, `C101_1`.
- **Para extender la serie a 2019** bastaría con agregar la edición 2020 al mapeo, sin `P30_7` ni `area_coactiva`, y confirmar `P69_1_T`. **Antes de 2019** habría que mapear código por código cada edición.

---

## 05b — RENAMU: tabla `renamu_municipal`

**Flujo:** primero se cargan todas las filas tal cual. Luego, tema por tema, se diagnostica qué trae el CSV (con filas de ejemplo) y se limpia ahí mismo, mostrando qué cambia. Al final se aplican las reglas de calidad, se escribe en Parquet, se cuadra y se anota en la bitácora. Usa el mapeo de `05a`: las variables de los KPIs en las ediciones 2021–2026 (años del dato 2020–2025).

### 1. Carga cruda
- **Qué entra:** 11 313 filas de **6 archivos, uno por edición**. Desde 2021, cada edición trae un solo CSV con todo el cuestionario (1 300–1 397 columnas), y cada fila es una municipalidad. Son 1 874 en 2021–2022, 1 891 en 2023–2025 y 1 892 en 2026.
- **Columnas:** solo 48 por edición, todas como texto:
  - la identificación (`ccdd`, `ccpp`, `ccdi`, el `Ubigeo` del CSV y el tipo);
  - los 43 códigos de variables y filtros del mapeo, con su nombre en minúsculas.
- **Códigos ausentes:** `P31_6` (2021–2023) y `P19` (2021–2022) no existen en esas ediciones y se cargan como columna vacía, para que todas tengan las mismas columnas.
- **Sin nombres:** departamento, provincia y distrito no se cargan. La conexión es el `ubigeo`, y en Gold los nombres salen de una sola fuente (SIAF).
- **Trazabilidad:** cada fila lleva su archivo, su `sha256`, la fecha de descarga y su número de fila.

### 2. Diagnóstico y limpieza (por tema)

Cada tema tiene dos partes: el **diagnóstico** (conteos por edición y filas de ejemplo tal como vienen) y la **limpieza** (la regla aplicada, los valores cambiados y las mismas filas después).

| Tema | Diagnóstico | Limpieza |
| --- | --- | --- |
| 2.1 Identificación | Completa (sin vacíos, repetidos ni `00`; el `Ubigeo` del CSV coincide siempre). Hay códigos sin el cero a la izquierda: 920 filas en 2023 (`ccdd`) y 4 en 2024. | Se completan a 2 dígitos (930 valores). `ubigeo` = `ccdd`+`ccpp`+`ccdi`: tiene 6 dígitos, es único y coincide con el del CSV. Luego se descarta el `Ubigeo` del CSV. |
| 2.2 Vacíos | Ninguno llega como celda vacía: 2021–2024 escriben un espacio y 2025–2026 `#¡NULO!`. Son ~21 000 celdas por edición y casi siempre preguntas saltadas. | Las tres formas de `nulos` pasan a `null` (129 156 valores). |
| 2.3 Tipo | Solo `1` (196 provinciales) y `2`. No hay vacíos ni centros poblados. | Se agregan `tipo_codigo` y la etiqueta `tipo_municipalidad`. |
| 2.4 Opción y sí/no | Todos los valores son los esperados. Hay `P31` en blanco en 20, 16 y 27 municipalidades (2023–2025): sin modalidades de pago, es un no. Además, `P44_1` está vacío cuando `P40_1` = 5 ("no realizó recojo"). | Número de la opción → sí, y `0` o vacío → no. Sí/no según el mapeo; vacío con el filtro en no → no. Solo queda nulo `pago_billetera` en 2021–2023 (no se preguntó). |
| 2.5 Conteos | Enteros ≥ 0 y sin vacíos sin explicar. En 2023, el bloque de licencias saltado (954 municipalidades) y `0` escrito cuando `P35_i` = 2. En 2026, 23 serenos = 0 con `P69_1` = 2 (coherente). | A entero. Vacío con el filtro en no, o con el bloque saltado → 0 (118 436 valores). Vacío con el filtro en sí → nulo (no hay). Licencias = suma de 11 columnas. Los totales cuadran con los KPIs (2025: planilla 193 743, locación 140 765, licencias 52 876). |
| 2.6 Montos | Coma decimal (2021–2022 y 2025–2026) y punto (2023–2024), sin separador de miles. 1 vacío (`130112`, 2023). 3 ingresos negativos en 2025 (`080501`, `090116` y `200205`). | `,` → `.` y a `double`. Vacío → nulo. Los negativos se conservan para que una regla de calidad los marque. |
| 2.7 Tabla normalizada | — | `anio_dato` sale del mapeo. Quedan 29 columnas: llaves, 17 variables con tipo (booleano, entero, decimal) y trazabilidad. Mismas filas que la carga cruda en cada edición (11 313), y se muestra el registro de cambios por paso. |

**Nulos que quedan:**
- `pago_billetera`: 5 639 (2021–2023, no se preguntó);
- `ing_corrientes` y `gas_corrientes`: 1 cada uno (`130112`, 2023).

### 3. Reglas de calidad

| # | Regla | Qué verifica | Acción | Resultado |
| --- | --- | --- | --- | --- |
| 1 | `SLV-F3-003` | `ubigeo` de 6 dígitos, sin `00`, y fila con datos | Cuarentena | 0 |
| 2 | `SLV-F3-001` | Una fila por municipalidad y edición | Cuarentena | 0 |
| 3 | `SLV-F3-002` | Tipo 1 o 2 (el 3 es fuera de alcance) | Cuarentena | 0 |
| 4 | `SLV-TODAS-001` | Privacidad: solo columnas permitidas | Detener | OK |
| 5 | `SLV-TODAS-002` | Cuadre de filas por archivo y de montos por edición | Detener | OK |
| 6 | `SLV-F3-006` | Montos y conteos no negativos | Registrar | 3 alertas: ingresos negativos en 2025 (`080501`, `090116`, `200205`) |
| 7 | `SLV-F3-008` (nueva) | Dato faltante: variable nula sin explicación (no cuenta `pago_billetera` antes de 2024) | Registrar | 1 alerta: `130112` en 2023, sin montos |

- **Cambios en `config.yaml`:** `SLV-F3-006` ahora abarca montos y conteos. Se agregó `SLV-F3-008`.
- **No se usan:** `SLV-F3-005` (total = suma de categorías) y `SLV-F3-007` (bandera de informante), que eran del cuadro de finanzas de la versión anterior.
- **Para Gold, al unir con el SIAF:** `SLV-F3-004` y `SLV-X-001`.
- **Dónde quedan las marcas:** las filas con alerta entran a Silver, con el id en `_alertas` y las variables faltantes en `_faltantes`.

### 4. Escritura en Parquet
- **Silver:** `data/silver/renamu_municipal/`, particionado por `edicion`: 11 313 filas, 6 archivos, 0,4 MB.
- **Cuarentena:** `data/quarantine/renamu_municipal/`, vacía, con `_regla` y `_motivo`.
- **Verificación:** se vuelve a leer lo escrito y se comparan filas, esquema y sumas.

### 5. Bitácora
Una línea en `data/silver/bitacora_ejecuciones.jsonl` con:
- el bloque `volumenes` (mismo formato que Bronze);
- las ediciones y los años del dato;
- los cambios de la limpieza por paso;
- el resultado de cada regla.

Luego se reconstruye `data/auditoria/volumenes.parquet`.

### 6. Resumen
- **Tabla `renamu_municipal`:** 11 313 filas (ediciones 2021–2026, años del dato 2020–2025).
- **Columnas:**
  - llaves (`edicion`, `anio_dato`, `ubigeo`, los tres códigos y el tipo);
  - 17 variables: 8 booleanas, 7 enteras y 2 montos;
  - `_alertas`, `_faltantes` y la trazabilidad.
- **Filas:** 0 en cuarentena y 0 fuera de alcance; 4 filas con alerta.
- **Versión anterior:** `renamu_finanzas` (2009–2026) está en el historial de git (commit `57b27e0`). Sus carpetas en `data/silver/` y `data/quarantine/` se eliminaron; la tabla se reconstruye corriendo esa versión.

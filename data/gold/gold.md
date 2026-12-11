# Capa Gold

Gold junta las tablas de Silver en un **modelo estrella** para los dashboards. Las tres fuentes ya llegan de Silver con variables con nombre, porque cada una tiene su mapeo en Silver (`03a`, `04a`, `05a`). Por eso Gold solo **integra**: alinea el año, asigna el perfil de cada municipalidad en cada año y separa la auditoría.

| Notebook | Qué hace | Estado |
| --- | --- | --- |
| `06a_gold_modelo` | Comprueba la llave entre fuentes; arma las 4 dimensiones y los 5 hechos del modelo analítico; cuadra con Silver | ✅ |
| `06b_gold_auditoria` | Arma el modelo de auditoría: ejecuciones, tablas, reglas, volúmenes, **embudo de filas**, verificaciones, cambios y alertas | ✅ |
| `07_gold_kpis` | Calcula los KPIs del catálogo `kpis.yaml` en la estrella `dim_kpi` + `fact_kpi` y los compara con `metricas/KPIs_dashboards.md` | ✅ |

> El mapeo del SIAF, que al principio iba en Gold, se movió a Silver (`03a_silver_siaf_mapeo`) para que las tres fuentes sigan el mismo patrón.

---

# Modelo (aprobado 2026-12-08)

Son **dos modelos separados**, sin relación entre ellos, más una **estrella de KPIs** calculados que comparte `dim_anio` con el analítico:

| Modelo | Para qué | Tablas |
| --- | --- | --- |
| **Analítico** | Los 6 dashboards y los KPIs A.1–A.5, que son sobre municipalidades | 4 dimensiones + 5 hechos |
| **Auditoría del pipeline** | Cómo corrió cada capa: por qué bajan las filas, reglas, cambios y alertas | 3 dimensiones + 7 hechos, con prefijo `aud_` |
| **KPIs** (decisión 2026-12-09) | Los KPIs ya calculados por año y grupo: Power BI los muestra sin DAX, y las medidas DAX se verifican contra ellos | `dim_kpi` + `fact_kpi` (+ `dim_anio`) |

## 1. Modelo analítico

**Estrella:** cada hecho se conecta directo a `dim_municipalidad`, `dim_anio` y `dim_perfil` (`ubigeo`, `anio`, `id_perfil`). **El SIAF va por mes** y se conecta además a `dim_mes`; las otras fuentes son anuales. No hay cadenas entre dimensiones ni relaciones de muchos a muchos.

```mermaid
erDiagram
    dim_municipalidad ||--o{ fact_municipalidad_anio : "ubigeo"
    dim_municipalidad ||--o{ fact_siaf : "ubigeo"
    dim_municipalidad ||--o{ fact_renamu : "ubigeo"
    dim_municipalidad ||--o{ fact_esat : "ubigeo"
    dim_municipalidad ||--o{ fact_cuestionario : "ubigeo"
    dim_anio ||--o{ fact_municipalidad_anio : "anio"
    dim_anio ||--o{ fact_siaf : "anio"
    dim_anio ||--o{ fact_renamu : "anio"
    dim_anio ||--o{ fact_esat : "anio"
    dim_anio ||--o{ fact_cuestionario : "anio"
    dim_perfil ||--o{ fact_municipalidad_anio : "id_perfil"
    dim_perfil ||--o{ fact_siaf : "id_perfil"
    dim_perfil ||--o{ fact_renamu : "id_perfil"
    dim_perfil ||--o{ fact_esat : "id_perfil"
    dim_perfil ||--o{ fact_cuestionario : "id_perfil"
    dim_mes ||--o{ fact_siaf : "mes"

    dim_municipalidad {
        string ubigeo PK "6 digitos"
        string sec_ejec "1 a 1 con ubigeo"
        string municipalidad "ultimo nombre del SIAF"
        string tipo_municipalidad "PROVINCIAL o DISTRITAL"
        string cod_departamento
        string departamento
        string cod_provincia
        string provincia
        string distrito
        string clasificacion "A-G o Sin clasificacion"
        string clasificacion_nombre
        int clasificacion_orden
    }
    dim_anio {
        int anio PK "2020-2026"
        string anio_etiqueta "2026 (ene-nov)"
        bool anio_parcial
        int ultimo_mes_siaf
        bool con_renamu
        bool con_cuestionario
    }
    dim_mes {
        int mes PK "1-12"
        string mes_nombre
        string mes_abrev
        int trimestre
        int semestre
    }
    dim_perfil {
        int id_perfil PK
        string meta_predial "Si, No"
        string tramo_equipo_rentas "0-1, 2-4, 5-14, 15+, Sin dato"
        string tramo_planilla "menos de 50 ... 500+, Sin dato"
        string tramo_planilla_locacion "idem"
        string quintil_autonomia "Q1-Q5, Sin dato"
        string nivel_practicas "0-1, 2-3, 4-6, Sin dato"
        string canales_digitales "0, 1, 2, Sin dato"
    }
    fact_municipalidad_anio {
        string ubigeo FK
        int anio FK
        int id_perfil FK
        bool en_siaf
        bool en_renamu
        bool en_esat
        bool en_cuestionario
        bool en_tres_fuentes "SIAF, RENAMU y ESAT"
        bool con_alerta "alguna fuente con alerta"
    }
    fact_siaf {
        string ubigeo FK
        int anio FK
        int mes FK
        int id_perfil FK
        double ingreso_anio
        double ingresos_propios
        double canon
        double canon_disponible
        double saldo_canon
        double predial
        double arbitrio_limpieza
        double arbitrio_serenazgo
        double arbitrio_parques
        bool con_alerta
    }
    fact_renamu {
        string ubigeo FK
        int anio FK
        int id_perfil FK
        int personal_planilla
        int personal_locacion
        int personal_rentas
        bool area_coactiva
        bool usa_srtm
        bool mesa_partes_virtual
        bool pago_web
        bool pago_billetera
        int licencias_edificacion
        int obras_verificadas
        int residuos_kg_dia
        double toneladas_residuos_anio
        bool relleno_sanitario
        bool serenazgo
        int serenos
        bool areas_verdes
        bool oficina_ambiental
        double ing_corrientes
        double gas_corrientes
        bool con_alerta
    }
    fact_esat {
        string ubigeo FK
        int anio FK
        int id_perfil FK
        double emision_monto
        int emision_predios
        double recaudacion_actual_ordinaria
        double recaudacion_actual_coactiva
        double recaudacion_anterior_ordinaria
        double recaudacion_anterior_coactiva
        double saldo_ordinario
        double saldo_coactivo
        double saldo_anterior
        double emision_final_monto
        int meses_informados
        bool anio_completo
        bool con_alerta
    }
    fact_cuestionario {
        string ubigeo FK
        int anio FK
        int id_perfil FK
        int personal_atm
        bool tiene_area_catastro
        bool plan_catastral
        bool usa_catastro
        bool indicador_morosidad
        bool proc_fiscalizacion
        bool segmenta_deuda
        bool estrategia_cobranza
        bool pago_internet
        int predios_fiscalizados
        double deuda_fiscalizacion
        int valores_emitidos_cantidad
        int practicas_tributarias "0-6"
        bool con_alerta
    }
```

### 1.1 Tablas

| Tabla | Una fila por | Filas (aprox.) | Sale de |
| --- | --- | --- | --- |
| `dim_municipalidad` | municipalidad | 1 892 | `siaf_municipal`, `siaf_ingreso` (ubicación), `sismepre_entidad` (clasificación) |
| `dim_anio` | año | 7 (2020–2026) | `siaf_municipal` + `config.yaml` |
| `dim_mes` | mes | 12 | fija (solo para `fact_siaf`) |
| `dim_perfil` | combinación de cortes que aparece | unos miles | calculada en `06a` |
| `fact_municipalidad_anio` | municipalidad × año en que aparece en al menos una fuente | 13 221 | las cuatro fuentes |
| `fact_siaf` | municipalidad × año × mes | 156 238 (13 220 municipalidades × año) | `siaf_municipal` (mensual) |
| `fact_renamu` | municipalidad × año (2020–2025) | 11 313 | `renamu_municipal` |
| `fact_esat` | municipalidad × año (2020–2026) | 5 366 | `sismepre_esat` (solo las medidas del predial) |
| `fact_cuestionario` | municipalidad × año (2022–2026) | 3 792 | `sismepre_cuestionario` (solo `con_kpi`), pasado de largo a ancho |

### 1.2 Reglas del modelo

**Cero, desconocido y no reportado:**

| Caso | Cómo se ve |
| --- | --- |
| **No reportado**: la fuente no tiene a esa municipalidad ese año | no hay fila en el hecho, y `en_<fuente>` = falso en `fact_municipalidad_anio` |
| **Desconocido o no se preguntó**: billetera antes de 2023, una respuesta faltante | fila con nulo en esa columna |
| **Cero real**: no tiene personal de rentas, no cobra el arbitrio | 0 (Silver ya convierte "vacío con el filtro en no" a 0) |

**Nunca se arrastran datos de un año a otro.** Si falta una fuente, el corte que depende de ella es **"Sin dato"**. Por ejemplo, en 2026 no hay RENAMU, así que el tramo del equipo de rentas es "Sin dato".

**Asignación del perfil:**
- `fact_municipalidad_anio` es el **único lugar donde se asigna** `id_perfil` a cada municipalidad × año. Los otros 4 hechos lo copian de ahí con la llave `ubigeo` + `anio`.
- El `06a` comprueba que cada municipalidad × año tenga un solo perfil y que los 5 hechos coincidan.

**Cortes de `dim_perfil`** (cada uno con su columna de orden para Power BI):

| Corte | Valores | Se calcula con | KPIs |
| --- | --- | --- | --- |
| `meta_predial` | Sí · No | está en `sismepre_entidad` ese año | 1.3 · A.1 |
| `tramo_equipo_rentas` | 0–1 · 2–4 · 5–14 · 15+ · Sin dato | `personal_rentas` (RENAMU) | 2.2 · 3.1 · 4.4 |
| `tramo_planilla` | menos de 50 · 50–149 · 150–499 · 500+ · Sin dato | `personal_planilla` (RENAMU) | 1.2 |
| `tramo_planilla_locacion` | igual | `personal_planilla + personal_locacion` | 1.2 (selector) |
| `quintil_autonomia` | Q1 (menos autónomo) … Q5 · Sin dato | ingresos propios ÷ ingreso del año (SIAF). Quintiles dentro de cada año, solo con ingreso del año > 0 | 5.2 · 6.1 |
| `nivel_practicas` | 0–1 · 2–3 · 4–6 · Sin dato | n.º de "sí" en las 6 prácticas. Si falta alguna respuesta, "Sin dato"; por eso 2026, que no tiene `pago_internet`, queda "Sin dato" | 2.3 |
| `canales_digitales` | 0 · 1 · 2 · Sin dato | mesa de partes virtual + pago web (RENAMU) | 6.2 |

**Otras decisiones:**
- **El SIAF va por mes** (decisión 2026-12-09):
  - permite comparar el año en curso con el mismo período del año anterior (2026 llega hasta noviembre);
  - muestra la estacionalidad: el predial se paga sobre todo en febrero, y en Lima 2025 fueron S/ 28 millones ese mes, frente a S/ 3–10 millones los demás;
  - los KPIs anuales suman los meses; el perfil y las alertas se calculan con el total del año.
- **Clasificación A–G:** son columnas de `dim_municipalidad`, no una dimensión propia. Es una sola por municipalidad (`SLV-F2-002`: 0 cambios en 1 449). Una tabla aparte sería un copo de nieve.
- **Los cocientes no se guardan** (autonomía, cobranza ÷ emisión, predial por trabajador…). Se calculan en Power BI:
  - los totales, como Σ ÷ Σ;
  - las medianas por municipalidad, recorriendo las filas. Por ejemplo, `MEDIANX(fact_municipalidad_anio, DIVIDE([Predial], [Personal rentas]))`.
- **Alertas:** en los hechos solo va `con_alerta` (sí/no), para que un KPI pueda excluir los casos marcados. El detalle (qué regla, por qué) está en `aud_fact_alerta`.
- **Cobertura (A.1, A.5):** se cuentan las filas de `fact_municipalidad_anio` con sus `en_*`. El universo del SISMEPRE (clasificación A–G) sale de `dim_municipalidad`.
- **Derivadas que se guardan:**
  - en el hecho de su fuente: `saldo_anterior` (ESAT, saldo del año anterior para el 4.2), `toneladas_residuos_anio` (RENAMU, kg/día × 365 ÷ 1 000) y `practicas_tributarias` (cuestionario);
  - en `dim_perfil`: los grupos.

### 1.3 Campos de los hechos y sus KPIs

| Hecho | Campo | Unidad | KPIs |
| --- | --- | --- | --- |
| `fact_siaf` | `ingreso_anio` | S/ | contexto D1 · 1.1 · 1.3 · 2.3 · 5.2 · 6.1 · 6.2 |
| | `ingresos_propios` | S/ | 1.1 · 1.2 · 1.4 · 2.3 · 2.4 · 5.2 · 6.1 · 6.2 |
| | `canon` | S/ | 1.3 |
| | `canon_disponible`, `saldo_canon` | S/ | 1.5 |
| | `predial` | S/ | contexto D2 · 2.1 · 2.4 · 3.3 · 4.3 · A.2 · A.4 |
| | `arbitrio_limpieza` | S/ | contexto D5 · 5.1 · 5.4 |
| | `arbitrio_serenazgo` | S/ | contexto D5 · 5.1 · 5.3 |
| | `arbitrio_parques` | S/ | contexto D5 |
| `fact_renamu` | `personal_planilla`, `personal_locacion` | personas | 1.2 · contexto D6 |
| | `personal_rentas` | personas | 2.1 · 3.4 · A.3 |
| | `area_coactiva` | sí/no | 4.2 |
| | `usa_srtm` | sí/no | 6.3 |
| | `mesa_partes_virtual`, `pago_web` | sí/no | 4.1 (corte) · 6.1 · 6.2 |
| | `pago_billetera` | sí/no (nulo antes de 2023) | 6.1 |
| | `licencias_edificacion`, `obras_verificadas` | n.º | 6.4 |
| | `residuos_kg_dia`, `toneladas_residuos_anio` | kg/día, t/año | 5.1 · 5.4 |
| | `relleno_sanitario` | sí/no | 5.2 |
| | `areas_verdes` | sí/no | 5.1 · 5.2 |
| | `oficina_ambiental` | sí/no | ninguno (antes 5.2) |
| | `serenazgo` | sí/no | 5.1 · 5.2 |
| | `serenos` | personas | 5.3 |
| | `ing_corrientes` | S/ | auditoría (frente al SIAF) |
| | `gas_corrientes` | S/ | 1.2 |
| `fact_esat` | `emision_monto`, `emision_predios` | S/, predios | contexto D4 · 3.2 · 4.1 |
| | `recaudacion_actual_ordinaria`, `recaudacion_actual_coactiva` | S/ | 4.1 · A.2 · A.4 |
| | `recaudacion_anterior_ordinaria`, `recaudacion_anterior_coactiva` | S/ | 4.2 |
| | `saldo_ordinario`, `saldo_coactivo` | S/ | contexto D4 · 4.3 |
| | `saldo_anterior` | S/ | 4.2 |
| | `emision_final_monto` | S/ | A.4 |
| | `meses_informados`, `anio_completo` | n.º, sí/no | filtro de 4.1 y 4.2 |
| `fact_cuestionario` | `personal_atm` | personas | A.3 |
| | `tiene_area_catastro`, `plan_catastral` | sí/no | 3.5 |
| | `usa_catastro` | sí/no | 2.2 · 2.3 · 3.5 |
| | `indicador_morosidad`, `proc_fiscalizacion`, `segmenta_deuda`, `estrategia_cobranza`, `pago_internet` | sí/no | 2.2 · 2.3 |
| | `predios_fiscalizados` | predios | contexto D3 · 3.1 · 3.2 · 3.4 |
| | `deuda_fiscalizacion` | S/ | 3.3 · A.4 |
| | `valores_emitidos_cantidad` | n.º | 4.4 |
| | `practicas_tributarias` | 0–6 | 2.2 · 2.3 |

---

## 2. Modelo de auditoría del pipeline (separado)

```mermaid
erDiagram
    aud_dim_ejecucion ||--o{ aud_fact_volumen : "run_id"
    aud_dim_ejecucion ||--o{ aud_fact_verificacion : "run_id"
    aud_dim_ejecucion ||--o{ aud_fact_cambio : "run_id"
    aud_dim_ejecucion ||--o{ aud_fact_paso : "run_id"
    aud_dim_tabla ||--o{ aud_fact_paso : "tabla_origen_id / tabla_destino_id"
    aud_dim_tabla ||--o{ aud_fact_volumen : "tabla_id"
    aud_dim_tabla ||--o{ aud_fact_alerta : "tabla_id"
    aud_dim_regla ||--o{ aud_fact_verificacion : "regla_id"
    aud_dim_regla ||--o{ aud_fact_alerta : "regla_id"

    aud_dim_ejecucion {
        string run_id PK
        string notebook "p. ej. 03b_silver_siaf"
        string capa "bronze, silver, gold"
        timestamp inicio_utc
        timestamp fin_utc
        double duracion_min
        bool es_ultima "ultima corrida de ese notebook"
        bool vigente "el notebook existe hoy"
    }
    aud_dim_regla {
        string regla_id PK "p. ej. SLV-F1-009"
        string capa
        string fuente
        string dimension "completitud, validez..."
        string descripcion
        string severidad
        string accion "cuarentena, registrar, detener"
    }
    aud_dim_tabla {
        string tabla_id PK "capa.tabla"
        string capa
        string tabla
        string fuente "F1, F2, F3, todas"
        string fuente_nombre "SIAF, SISMEPRE, RENAMU"
        string entidad "MEF, INEI"
        string descripcion
        string una_fila_por
        bool vigente
    }
    aud_fact_paso {
        string run_id FK
        string tabla_origen_id FK
        string tabla_destino_id FK
        int orden
        string tipo "fuera_de_alcance, descartada, agregacion..."
        string motivo
        bigint filas_antes
        bigint filas "salen o se juntan"
        bigint filas_despues
    }
    aud_fact_volumen {
        string run_id FK
        string fuente FK
        string capa
        string tabla
        int archivos
        bigint filas
        double mb
        string fecha_datos
        bigint filas_carga_cruda
        bigint filas_usadas
        bigint filas_descartadas
        bigint filas_cuarentena
        bigint filas_fuera_de_alcance
        bigint filas_consolidadas
    }
    aud_fact_verificacion {
        string run_id FK
        string regla_id FK
        bigint filas_evaluadas
        bigint filas_fallidas
        double pct_fallidas
        string estado "OK, ALERTA, CUARENTENA, DETENIDO"
        string nota
    }
    aud_fact_cambio {
        string run_id FK
        string paso "p. ej. 4.3 espacios"
        bigint valores_cambiados
    }
    aud_fact_alerta {
        string fuente FK
        string regla_id FK
        string tabla "tabla Silver o Gold"
        string ubigeo "sin relacion con el modelo analitico"
        int anio
        bigint filas "filas marcadas"
    }
```

| Tabla | Una fila por | Sale de |
| --- | --- | --- |
| `aud_dim_ejecucion` | corrida de un notebook | bitácoras `data/<capa>/bitacora_ejecuciones.jsonl` |
| `aud_dim_regla` | regla de calidad | `config.yaml → reglas_calidad`, más las reglas de Gold del A.4 (cobranza > 100 % de la emisión, deuda generada > 100 % del predial) |
| `aud_dim_tabla` | capa × tabla | volúmenes y pasos de las bitácoras |
| `aud_fact_volumen` | corrida × tabla | bloque `volumenes` de cada bitácora |
| `aud_fact_paso` | corrida × origen × destino × paso | bloque `pasos` de cada bitácora: cada notebook anota su embudo con `auditoria.embudo` |
| `aud_fact_verificacion` | corrida × verificación | bloque `verificaciones` de cada bitácora |
| `aud_fact_cambio` | corrida × paso de limpieza | bloque `cambios_limpieza` de cada bitácora |
| `aud_fact_alerta` | tabla × regla × municipalidad × año | `_alertas` de las tablas Silver y las alertas de Gold. En `siaf_ingreso`, las filas se cuentan por municipalidad × año |
| `aud_fact_cuarentena` | fila en cuarentena | `data/quarantine`, con la pregunta del cuestionario a la que respondía |
| `aud_fact_muestra` | ejemplo de alerta | hasta 10 por regla, de Silver: municipalidad, columna, valor y motivo |

**Por qué va separado:**
- describe corridas, no municipalidades;
- si se conectara a `dim_anio` o `dim_municipalidad`, los filtros de los dashboards cambiarían los conteos del pipeline;
- `aud_fact_alerta` guarda `ubigeo` y `anio` como texto: si algún día se quiere ver qué municipalidades tienen alertas, se puede relacionar sin tocar lo demás.

**Dashboard de auditoría:**
- A.1–A.5 salen del modelo analítico (cobertura, concordancias, registros a revisar);
- el estado del pipeline (embudo de filas, reglas, cambios, alertas, historial de corridas) sale de este modelo.

---

## 06a — Resultado

Un Parquet por tabla en `data/gold/` (7 MB). No van particionados porque son chicos y así Power BI los lee directo.

| Tabla | Filas | Columnas |
| --- | --- | --- |
| `dim_municipalidad` | 1 892 | 12 |
| `dim_anio` | 7 | 6 |
| `dim_mes` | 12 | 5 |
| `dim_perfil` | 919 | 15 |
| `fact_municipalidad_anio` | 13 221 | 9 |
| `fact_siaf` | 156 238 | 13 |
| `fact_renamu` | 11 313 | 24 |
| `fact_esat` | 5 366 | 16 |
| `fact_cuestionario` | 3 792 | 17 |

Cada tabla lleva `_run_id`.

### 1–2. Carga y llave
- En el SIAF, `sec_ejec` y `ubigeo` son 1 a 1: 1 892 municipalidades.
- **Municipalidades por año:**

  | Año | SIAF | RENAMU | Meta | ESAT | Cuestionario |
  | --- | --- | --- | --- | --- | --- |
  | 2020 | 1 874 | 1 874 | 745 | 644 | — |
  | 2021 | 1 890 | 1 874 | 745 | 656 | — |
  | 2022 | 1 890 | 1 891 | 745 | 625 | 589 |
  | 2023 | 1 891 | 1 891 | 681 | 897 | 819 |
  | 2024 | 1 891 | 1 891 | 1 131 | 953 | 887 |
  | 2025 | 1 892 | 1 892 | 1 169 | 944 | 852 |
  | 2026 | 1 892 | — | 1 354 | 647 | 645 |

- **Única municipalidad × año sin pareja en el SIAF:** `130112` en 2022. Está en el RENAMU, pero no tiene montos del SIAF ese año. Entra a `fact_municipalidad_anio` con `en_siaf` = falso.
- **El ESAT y el cuestionario traen municipalidades sin meta ese año** (261 en el ESAT 2023). Son las que entraron a la meta en 2024 e informaron sobre 2023. Se guardan igual; la meta sale de la lista de cada año.

### 3. Dimensiones
- **Clasificación:** A 74 · B 122 · C 42 · D 129 · E 378 · F 509 · G 637. La del SISMEPRE (1 449) se completa con la lista del MEF (442, D-017). Sin clasificación: 1 (Santa Rosa de Loreto, 160405, distrito creado después de la lista del MEF).
- **Nombre y ubicación:** los del último mes del SIAF.
- **2026:** "2026 (ene–nov)", sin RENAMU.

### 4. Perfil
- **919 perfiles.** Los "Sin dato" aparecen solo donde falta la fuente:
  - en 2026, todos los cortes del RENAMU y el nivel de prácticas (el cuestionario 2026 no trae `pago_internet`);
  - en 2021, las 16 municipalidades que no están en el RENAMU;
  - el nivel de prácticas, en las municipalidades que no respondieron las 6 prácticas.
- **Nivel de prácticas:** tiene valor en 406 municipalidades en 2022, 521 en 2023, 736 en 2024 y 765 en 2025.
- **Quintiles de autonomía:** unos 378 por quintil cada año.

### 5–6. Hechos y tabla normalizada
- **Ninguna dimensión tiene nulos.** Los nulos de los hechos son datos desconocidos:
  - `pago_billetera` en 2020–2022;
  - la emisión final del ESAT antes de 2023 y el saldo de 2026;
  - en el cuestionario, las filas que solo tienen datos del año anterior.
- **`con_alerta`:** 80 municipalidades × año (17 del SIAF, 4 del RENAMU, 18 del ESAT y 41 del cuestionario). En `fact_siaf`, las 17 se marcan en todos sus meses: 193 filas.
  - No cuenta `SLV-F2-006` (año incompleto del ESAT), que ya está en `anio_completo`.

### 7. Reglas

| Regla | Qué verifica | Resultado |
| --- | --- | --- |
| `GLD-TODAS-001` | Llave única en las 9 tablas | OK |
| `GLD-TODAS-002` | Integridad referencial | OK |
| `GLD-TODAS-003` | Un perfil por municipalidad × año en los 5 hechos | OK |
| `GLD-TODAS-004` | Cuadre con Silver: filas y 42 medidas (montos, n.º de sí y las 35 013 respuestas con KPI) | OK, exacto |
| `GLD-TODAS-005` | Cobertura y marcas `en_*` | OK |

---

## 06b — Resultado

**Modelo de auditoría** en `data/gold/aud_*.parquet` (unos 125 KB): 3 dimensiones y 7 hechos, con las reglas `GLD-AUD-001` a `005` en OK. La fuente es un atributo de `aud_dim_tabla` (decisión 2026-12-09: no lleva dimensión propia).

| Tabla | Filas |
| --- | --- |
| `aud_dim_ejecucion` | 79 |
| `aud_dim_tabla` | 39 |
| `aud_dim_regla` | 69 |
| `aud_fact_volumen` | 252 |
| `aud_fact_paso` | 60 |
| `aud_fact_verificacion` | 526 |
| `aud_fact_cambio` | 216 |
| `aud_fact_alerta` | 21 076 |
| `aud_fact_cuarentena` | 9 |
| `aud_fact_muestra` | 54 |

**Embudo de filas (decisión 2026-12-09):** cada notebook anota en su bitácora los pasos por los que bajan sus filas (`src/auditoria.embudo`), con tipo y motivo. Los tipos son:
- **salen:** `fuera_de_alcance`, `fuera_del_periodo`, `descartada`, `cuarentena`, `catalogo`;
- **se juntan:** `consolidacion`, `agregacion`, `pivote`;
- **no pasan, pero siguen en su tabla:** `filtro`;
- **pasan igual:** `sin_cambio`.

`GLD-AUD-003` comprueba que:
- cada paso cuadra (antes − filas = después);
- los pasos se encadenan;
- el inicio y el final coinciden con los volúmenes de las tablas;
- las filas de Bronze se reparten completas: SIAF 15 204 055, SISMEPRE 493 843 y RENAMU 2 240 471.

**Estado actual:** es la última corrida de cada notebook vigente. Las corridas del antiguo `03_siaf` y la tabla `renamu_finanzas` quedan en el historial con `vigente = no`.

---

## 07 — Resultado

**Estrella de KPIs** en `data/gold/dim_kpi.parquet` y `fact_kpi.parquet` (unos 130 KB), con las reglas `GLD-KPI-001` a `006` en OK; la `007` registra los casos atípicos.

```mermaid
erDiagram
    dim_kpi ||--o{ fact_kpi : "id_kpi"
    dim_anio ||--o{ fact_kpi : "anio"
    dim_kpi {
        string id_kpi PK "1.1, 3.5a, A.2..."
        string nombre
        string dashboard "1 a 6, A"
        string formula
        string unidad "porcentaje, soles, meses..."
        string formato "formato de Power BI"
        string meta_tipo "sube, baja, minimo, rango, ninguna"
        float meta_valor
        string meta_texto
        string fuentes
    }
    fact_kpi {
        string id_kpi FK
        int anio FK
        string corte "total, clasificacion, tramo..."
        string grupo "Total, A, 0–1..."
        int grupo_orden
        string subgrupo "corte doble"
        bool es_total
        float valor "porcentajes × 100"
        float numerador
        float denominador
        int n_municipalidades
        float valor_anterior
        float variacion_pct
        float variacion_puntos
        bool cumple_meta
    }
```

| Tabla | Filas | Una fila por |
| --- | --- | --- |
| `dim_kpi` | 55 | KPI: 28 de los dashboards (algunos en partes: 3.5a–c, 5.1a–c, 5.2a–c, 6.1a–c), 10 de contexto y 13 de auditoría |
| `fact_kpi` | 2 921 | KPI × año × corte × grupo (y subgrupo en los cortes dobles) |

- **Catálogo:** `data/gold/kpis.yaml` es la definición única: fórmula, filtro (el universo), `excluir` (casos atípicos que se quitan), cálculo del total y de los grupos, cortes, años, unidad y meta. El texto de lectura sigue en `metricas/KPIs_dashboards.md`.
- **Base del cálculo:** una fila por municipalidad × año (las 13 221 de `fact_municipalidad_anio`), con el SIAF sumado por año, los cortes del perfil y las columnas derivadas. Los KPIs de ingreso, predial y arbitrios se calculan por mes, para comparar el año en curso con los mismos meses del anterior.
- **Numerador y denominador** se guardan en los cálculos aditivos (suma, conteo, ratio, proporción). En medianas y correlación quedan nulos.
- **Reglas:**
  - `GLD-KPI-005`: en los 309 cortes × año aditivos, los grupos suman el Total;
  - `GLD-KPI-006`: los 10 KPIs de contexto dan lo mismo que sumar los hechos directamente, sin los atípicos que el KPI excluye;
  - `GLD-KPI-007`: cuenta las municipalidades × año con algún caso atípico (sección `atipicos` de `kpis.yaml`).
- **Comparación con el documento:** las 36 lecturas coinciden.
- **Decisiones del cálculo:**
  - 4.2 empieza en 2021, porque necesita el saldo del año anterior;
  - A.1b usa como universo la meta del predial del año, no las 1 449 municipalidades que alguna vez tuvieron clasificación;
  - A.3 excluye los registros con alerta. En 2025, una municipalidad declara 2 480 trabajadores de rentas y bajaba la correlación a 0,34. Sin las alertas queda entre 0,87 y 0,91 todos los años.


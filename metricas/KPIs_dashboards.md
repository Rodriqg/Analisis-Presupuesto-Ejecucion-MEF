# KPIs de los dashboards municipales (SIAF + RENAMU + SISMEPRE)

## Contexto

Proyecto de inteligencia de negocios sobre las municipalidades del Perú (1 891 municipalidades). Se construyen 6 dashboards en Power BI. Cada KPI combina al menos dos fuentes: la tasa sale del SIAF y se corta por una dimensión del RENAMU o del SISMEPRE.

**Pregunta general:** ¿las municipalidades tienen capacidad para generar y gestionar sus propios ingresos?

## Fuentes

| Fuente | Entidad | Qué aporta |
| --- | --- | --- |
| **SIAF** — Presupuesto y ejecución de ingresos | MEF | Recaudado de cada municipalidad por mes, rubro y genérica |
| **RENAMU** — Registro Nacional de Municipalidades | INEI | Encuesta anual: tipo de municipalidad (provincial o distrital), personal (planilla, locación y rentas), servicios, canales digitales, licencias y gasto corriente declarado |
| **SISMEPRE** — Seguimiento de la meta del impuesto predial | MEF | Clasificación A–G, municipalidades con meta del predial y cuestionario de gestión tributaria (prácticas de la oficina de rentas) |

- **Cruce:** municipalidad (`ubigeo`) + año; el SISMEPRE se une por `sec_ejec` → `ubigeo`.
- **Año en curso (2026):** llega hasta noviembre. Las tarjetas de contexto lo comparan con el **mismo período del año anterior** (enero–noviembre 2025), no con el año completo. El SIAF va por mes en el modelo para poder hacerlo.
- **Período:** 2020–2025 (año del dato). La edición *N* del RENAMU describe el año *N − 1*. El cuestionario del SISMEPRE existe desde 2022, así que los KPIs que lo usan van de 2022 a 2025.

## Definiciones

| Término | Definición |
| --- | --- |
| **Ingreso del año** | Recaudado del SIAF sin los saldos de balance (genérica 9), que son dinero de años anteriores no gastado, ni el endeudamiento (genérica 8), que son préstamos que se devuelven (decisión 2026-12-08; antes solo se quitaban los saldos) |
| **Ingresos propios** | Rubros 08 (impuestos municipales) + 09 (recursos directamente recaudados), sin saldos de balance |
| **Canon** | Rubro 18 (canon, sobrecanon y regalías), sin saldos de balance |
| **Canon disponible** | Todo el rubro 18 del año, incluido el saldo que llega del año anterior |
| **Gasto corriente** | Gastos corrientes declarados al RENAMU: planilla, bienes y servicios, mantenimiento. Sin inversión ni servicio de la deuda |
| **Clasificación A–G** | A provinciales de ciudad principal · B provinciales no principales · C Lima Metropolitana · D otras ciudades principales · E distritos con más de 70 % de población urbana · F distritos con 35–70 % · G distritos con menos de 35 %. Fuente: SISMEPRE y, para las 442 municipalidades que nunca estuvieron en la meta del predial, la clasificación municipal del MEF (F4); las dos coinciden donde existen |
| **Meta del predial** | Municipalidades en la lista oficial de la meta del impuesto predial del MEF (SISMEPRE, `entidad_estado`): 1 131 en 2024 |
| **Mediana del grupo** | Valor de la municipalidad típica de una misma clasificación A–G |
| **Predial** | Impuesto predial recaudado en el SIAF (predial y predial por regularización tributaria), sin saldos de balance |
| **Equipo de rentas** | Personal que trabaja solo en la administración tributaria municipal (RENAMU, `P32_1_T`) |
| **Personal en planilla** | Trabajadores con vínculo laboral al 31 de diciembre: D.L. 276 (nombrados y contratados), D.L. 728 y CAS (RENAMU, `P19D_T`) |
| **Personal por locación** | Personas contratadas por locación u orden de servicios, sin vínculo laboral, al 31 de diciembre (RENAMU, `P19A_1_T`). Se paga como bienes y servicios, no como planilla |
| **Prácticas tributarias** | 6 preguntas de sí o no del cuestionario del SISMEPRE: usa el catastro en la gestión del predial · usa un indicador de morosidad · tiene una estrategia de cobranza · segmenta la deuda · tiene un procedimiento de fiscalización aprobado · ofrece pago por internet |

---

## Dashboard 1 — Panorama financiero y dependencia

*¿Cuánto dinero tienen las municipalidades, de dónde viene y cuánto generan ellas mismas?*

**Filtros:** año · departamento · provincia · distrito · clasificación A–G.

### Diseño

| Zona | Visual | KPI |
| --- | --- | --- |
| Tarjeta | Ingreso del año, con la variación frente al año anterior | Contexto |
| Tarjeta | Autonomía fiscal | 1.1 (total) |
| Tarjeta | Cobertura del gasto corriente | 1.2 (total) |
| Gráfico 1 · Evolución financiera | Líneas 2020–2025: autonomía, cobertura y dependencia del canon | 1.1, 1.2, 1.3 |
| Gráfico 2 · Comparación entre grupos | Barras con selector: clasificación (1.1), tamaño de personal (1.2, con un segundo selector: planilla / planilla + locación), meta del predial (1.3) | 1.1, 1.2, 1.3 |
| Gráfico 3 · Desempeño territorial | Mapa coroplético + ranking por departamento | 1.4 |
| Gráfico 4 · Canon no arrastrado | Columnas por año (agregado nacional) | 1.5 |

Los gráficos 1 y 4 muestran siempre 2020–2025 (no les afecta el filtro de año).

### Resultados principales

| KPI | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
| --- | --- | --- | --- | --- | --- | --- |
| Ingreso del año (millones S/) | 17 143 | 24 376 | 31 641 | 29 704 | 29 984 | 31 598 |
| 1.1 Autonomía fiscal | 29,3 % | 27,5 % | 22,9 % | 26,2 % | 29,0 % | 30,5 % |
| 1.2 Cobertura del gasto corriente | 32,5 % | 42,1 % | 43,3 % | 44,3 % | 46,3 % | 48,0 % |
| 1.3 Dependencia del canon | 35,6 % | 36,3 % | 45,1 % | 40,0 % | 37,8 % | 38,5 % |
| 1.5 Canon no arrastrado al año siguiente | 58,9 % | 57,7 % | 63,7 % | 63,1 % | 69,6 % | 73,0 % |

### Contexto · Ingreso del año
- **Fórmula:** Σ recaudado sin saldos de balance ni endeudamiento; debajo, (ingreso *t* − ingreso *t − 1*) ÷ ingreso *t − 1*. Para el año en curso, la variación se calcula contra los mismos meses del año anterior.
- **Origen:** SIAF.
- **Granularidad / Frecuencia:** municipalidad × año × mes / mensual (se muestra el total del año o el acumulado al último mes).
- **Meta:** no tiene; da la escala del dashboard.
- **Visual:** tarjeta.
- **Lectura:** S/ 31 598 millones en 2025, +5,4 % frente a 2024. En 2026 (enero–noviembre), S/ 34 826 millones: +17,8 % frente a enero–noviembre 2025 (S/ 29 557 millones), sobre todo por el canon.

### 1.1 Autonomía fiscal por clasificación
- **Fórmula:** Σ ingresos propios ÷ Σ ingreso del año, por clasificación A–G.
- **Origen:** SIAF + SISMEPRE (clasificación A–G).
- **Granularidad / Frecuencia:** clasificación × año / anual.
- **Meta:** ≥ el año anterior.
- **Visual:** tarjeta · gráfico 1 · gráfico 2 (vista "clasificación").
- **Interpretación:** de cada sol que entra en el año, cuánto genera la propia municipalidad.
- **Lectura:** 30,5 % en 2025 (29,0 % en 2024): cumple la meta. Sin el endeudamiento, 2020 ya no aparece como el año menos autónomo (29,3 %); el más bajo es 2022 (22,9 %), por el pico del canon. Por clasificación (2025): C 81 % · A 44 % · D 25 % · E 17 % · B 10 % · F 8 % · G 4,3 %. Las municipalidades con meta del predial (1 169) generan el 33 % de sus ingresos; las que no la tienen (723), el 5 %.
- **Acción (hipótesis):** comparar cada municipalidad con su grupo y no con Lima; priorizar la asistencia técnica en recaudación en B, F y G.

### 1.2 Cobertura del gasto corriente por tamaño de planilla
- **Fórmula:** ingresos propios ÷ gasto corriente. Total: Σ ÷ Σ. Por tramo de personal (menos de 50, 50–149, 150–499, 500 o más trabajadores): mediana. El tramo se calcula con el **personal en planilla** o con **planilla + locación**, según el selector.
- **Origen:** SIAF + RENAMU (gasto corriente `C97_1`, personal en planilla `P19D_T` y por locación `P19A_1_T`).
- **Granularidad / Frecuencia:** municipalidad × año / anual.
- **Meta:** 100 % (paga su operación con lo que genera); en el corto plazo, subir respecto al año anterior.
- **Visual:** tarjeta · gráfico 1 · gráfico 2 (vista "planilla", con el selector planilla / planilla + locación).
- **Nota (personal):** la locación es el 42 % del personal municipal (2024). Con ella, unas 300 municipalidades suben de tramo: las de menos de 50 trabajadores pasan de 1 334 a 1 033.
- **Interpretación:** qué proporción del gasto corriente registrado equivale a los ingresos propios que genera la municipalidad. Es una comparación de montos: no indica qué ingresos financian cada gasto ni simula qué pasaría sin transferencias.
- **Lectura:** 48,0 % en 2025, subiendo cada año desde 2020 (32,5 %). La municipalidad típica cubre solo el 9,5 % y apenas el 2 % llega al 100 % (2024). Por tramo (mediana, 2024), con el personal en planilla: menos de 50 trabajadores 6,6 % (1 334 municipalidades) · 50–149 16 % · 150–499 26 % · 500 o más 49 %. Con planilla + locación: 6,1 % (1 033) · 9,6 % · 23 % · 42 %.
- **Acción (hipótesis):** no financiar más planilla con transferencias en las municipalidades pequeñas.

### 1.3 Dependencia del canon según meta predial
- **Fórmula:** Σ canon ÷ Σ ingreso del año, para municipalidades con y sin meta del predial.
- **Origen:** SIAF + SISMEPRE (meta del predial).
- **Granularidad / Frecuencia:** grupo × año / anual.
- **Meta:** ≤ el año anterior.
- **Visual:** gráfico 1 · gráfico 2 (vista "meta predial").
- **Interpretación:** qué parte del dinero depende del precio de los minerales y el petróleo.
- **Lectura:** 38,5 % en 2025, con pico en 2022 (45,1 %). Con la lista oficial de la meta del predial (2024), las municipalidades sin meta (760) dependen del canon el 46 % y las que tienen meta (1 131) el 37 %; su autonomía es de 4,6 % frente a 32 %. La diferencia en el canon es menor que con el cálculo preliminar (56 % frente a 28 %), porque la lista oficial incluye desde 2024 a muchos distritos rurales (F y G), que dependen del canon. Por clasificación: G 63 % · E y F 53 % · D 48 % · B 35 % · A 26 % · C 1 %. Es una asociación: la meta del predial se asigna sobre todo a las más urbanas.
- **Acción (hipótesis):** en las que dependen del canon y no tienen meta del predial, crear reservas para años de canon bajo y empezar a gestionar el predial.

### 1.4 Municipalidades sobre su grupo, por departamento
- **Fórmula:** n.º de municipalidades del departamento con autonomía mayor que la mediana de su clasificación A–G ÷ n.º de municipalidades del departamento.
- **Origen:** SIAF + SISMEPRE (mediana de la clasificación A–G).
- **Granularidad / Frecuencia:** departamento × año / anual.
- **Meta:** ≥ 50 % (igual que sus pares).
- **Visual:** gráfico 3.
- **Interpretación:** si las municipalidades de un departamento rinden más o menos que las de su mismo tipo; no castiga a los departamentos con muchas municipalidades rurales.
- **Lectura (2024):** Madre de Dios 82 % · Callao 71 % · Lima 69 % · Lambayeque 68 % · Arequipa 68 % arriba; Loreto 13 % · Piura 32 % · Moquegua 33 % · Pasco 35 % · Cusco 35 % abajo. Cusco y Moquegua reciben mucho canon, pero generan poco propio.
- **Acción (hipótesis):** replicar las prácticas de rentas y cobranza de Madre de Dios y Arequipa en Loreto y Pasco; en Cusco y Moquegua, usar el canon para fortalecer la recaudación propia.

### 1.5 Canon no arrastrado al año siguiente
- **Fórmula:** 1 − (saldo de balance de canon registrado en *t + 1* ÷ canon disponible en *t*). Serie: agregado nacional (Σ ÷ Σ); por clasificación: mediana.
- **Origen:** SIAF (rubro 18 y saldos de balance) + SISMEPRE (clasificación A–G).
- **Granularidad / Frecuencia:** clasificación × año / anual.
- **Meta:** ≥ el año anterior (sin fijar 100 %: algunas obras toman más de un año y es normal que quede saldo).
- **Visual:** gráfico 4.
- **Interpretación:** qué parte del canon disponible no aparece como saldo de balance al año siguiente. Es un indicador indirecto del aprovechamiento del canon, no una medida de ejecución del gasto: no prueba que lo que no quedó como saldo se haya convertido en obras.
- **Lectura:** 73,0 % en 2025, frente a 58,9 % en 2020: sube, pero cerca de un cuarto del canon disponible pasa como saldo al año siguiente. Por clasificación (mediana, 2024): A 70 % · D 71 % · B 72 % · C 77 % · G 79 % · E 81 % · F 81 %. En Áncash (S/ 3 629 millones disponibles) y Arequipa (S/ 2 004 millones), el 57–58 % no pasa como saldo; en el Cusco, el 89 %.
- **Acción (hipótesis):** en las municipalidades que acumulan saldo de canon, apoyar la formulación de proyectos para convertirlo en obras.

### Fuentes por KPI

| KPI | SIAF | RENAMU | SISMEPRE |
| --- | --- | --- | --- |
| 1.1 Autonomía fiscal por clasificación | ✔ | | ✔ |
| 1.2 Cobertura del gasto corriente por tamaño de planilla | ✔ | ✔ | |
| 1.3 Dependencia del canon según meta predial | ✔ | | ✔ |
| 1.4 Municipalidades sobre su grupo, por departamento | ✔ | | ✔ |
| 1.5 Canon no arrastrado al año siguiente | ✔ | | ✔ |

---

## Dashboard 2 — Gestión tributaria

*¿Quién tiene capacidad para cobrar sus tributos, y a las que se organizan mejor les rinde?*

**Filtros:** año · departamento · provincia · distrito · clasificación A–G.

### Diseño

| Zona | Visual | KPI |
| --- | --- | --- |
| Tarjeta | Predial recaudado, con la variación frente al año anterior | Contexto |
| Tarjeta | Recaudación predial por trabajador (mediana) | 2.1 (total) |
| Tarjeta | % de municipalidades con 4 o más prácticas tributarias | 2.2 (total) |
| Gráfico 1 · Capacidad por grupo | Barras por clasificación A–G | 2.1 |
| Gráfico 2 · Prácticas y equipo | Barras por tamaño del equipo de rentas | 2.2 |
| Gráfico 3 · Prácticas y autonomía | Columnas por nivel de prácticas (0–1, 2–3, 4–6) | 2.3 |
| Gráfico 4 · Importancia del predial | Columnas por clasificación A–G | 2.4 |

Con **una sola municipalidad** elegida, los porcentajes por grupo solo darían 0 % o 100 %. Por eso el gráfico 1 pasa a su predial por trabajador año a año, el gráfico 2 a sus 6 prácticas por año (✔/✖) frente a su clasificación, y los gráficos 3 y 4 la comparan con todo el Perú. Si el equipo de rentas del RENAMU y el del SISMEPRE difieren 3 veces o más, se avisa que el dato está por confirmar.

### Resultados principales (2024)

| KPI | Total | Corte principal |
| --- | --- | --- |
| Predial recaudado | S/ 2 930 millones (S/ 3 148 millones en 2025) | 2020: S/ 1 748 · 2021: 2 264 · 2022: 2 389 · 2023: 2 711 millones |
| 2.1 Recaudación predial por trabajador | S/ 54 mil (mediana) | G S/ 16 mil · C S/ 451 mil |
| 2.2 Adopción de prácticas tributarias | 19 % con 4 o más | Equipo de 0–1 personas: 6 % · de 15 o más: 47 % |
| 2.3 Autonomía fiscal según prácticas | — | 0–1 prácticas: 7 % · 4–6 prácticas: 29 % |
| 2.4 Participación del predial | 34 % de los ingresos propios | D 45 % · G 17 % |

### Contexto · Predial recaudado
- **Fórmula:** Σ predial recaudado; debajo, (predial *t* − predial *t − 1*) ÷ predial *t − 1*. Para el año en curso, contra los mismos meses del año anterior.
- **Origen:** SIAF.
- **Granularidad / Frecuencia:** municipalidad × año × mes / mensual (total del año o acumulado al último mes).
- **Meta:** no tiene; da la escala del dashboard.
- **Visual:** tarjeta.
- **Lectura:** S/ 3 148 millones en 2025, +7,5 % frente a 2024; creció 80 % desde 2020 (S/ 1 748 millones). Es estacional: en 2025, febrero concentró el 19,5 % del año (vencimiento de la primera cuota) y marzo el 10,8 %. En 2026 (enero–noviembre), S/ 2 772 millones: −3,3 % frente a enero–noviembre 2025 (S/ 2 866 millones). Es preliminar, porque 285 municipalidades todavía no registran noviembre.

### 2.1 Recaudación predial por trabajador
- **Fórmula:** mediana de (predial recaudado ÷ equipo de rentas) de cada municipalidad, por clasificación A–G. Solo entran las municipalidades con equipo de rentas y predial mayores que cero.
- **Origen:** SIAF (predial) + RENAMU (equipo de rentas) + SISMEPRE (clasificación A–G).
- **Granularidad / Frecuencia:** municipalidad × año / anual.
- **Meta:** ≥ el año anterior dentro de cada clasificación.
- **Visual:** tarjeta (mediana nacional) · gráfico 1.
- **Interpretación:** cuánto predial entra por cada persona dedicada a rentas. No mide la productividad del trabajador: depende también del tamaño de la base tributaria, del valor de los predios y de si el catastro está actualizado. Por eso se compara solo dentro de la misma clasificación.
- **Lectura (2024):** la municipalidad típica recauda S/ 54 mil de predial por trabajador de rentas (1 125 municipalidades). Por clasificación: G S/ 16 mil · F 38 mil · B 46 mil · E 63 mil · A 165 mil · D 177 mil · C S/ 451 mil. Una de cada tres municipalidades (33 %, 632) no tiene equipo de rentas.
- **Acción (hipótesis):** en las municipalidades muy por debajo de la mediana de su grupo, revisar primero la base tributaria y el catastro antes de cambiar el tamaño del equipo.

### 2.2 Adopción de prácticas tributarias según tamaño del equipo
- **Fórmula:** n.º de municipalidades con 4 o más de las 6 prácticas tributarias ÷ n.º de municipalidades que respondieron el cuestionario, por tramo del equipo de rentas (0–1, 2–4, 5–14, 15 o más personas).
- **Origen:** SISMEPRE (cuestionario) + RENAMU (equipo de rentas).
- **Granularidad / Frecuencia:** tramo × año / anual, 2022–2025.
- **Meta:** ≥ el año anterior.
- **Visual:** tarjeta (% total) · gráfico 2.
- **Interpretación:** si las oficinas de rentas pequeñas pueden aplicar una gestión ordenada del predial o si les falta personal para hacerlo.
- **Lectura (2024):** solo el 19 % aplica 4 o más prácticas (137 de 736). Con un equipo de 0–1 personas, el 6 %; de 2–4, el 9 %; de 5–14, el 20 %; de 15 o más, el 47 %. Por clasificación: C 78 % · A 45 % · D 21 % · B 16 % · E 9 % · G 7 % · F 6 %. Baja cada año (36 % en 2022, 30 % en 2023, 16 % en 2025), pero el grupo que responde también cambia y crece (A.5). La práctica menos frecuente es el pago por internet (11 % en 2024). El cálculo preliminar daba 23 %; la diferencia está por confirmar en el mapeo de las 6 preguntas (`sismepre_mapeo.yaml`).
- **Acción (hipótesis):** en las oficinas de 0–4 personas, empezar por las prácticas que no requieren más personal (indicador de morosidad, segmentación de la deuda) con plantillas y asistencia del MEF.

### 2.3 Autonomía fiscal según prácticas de gestión
- **Fórmula:** mediana de (ingresos propios ÷ ingreso del año) de cada municipalidad, por nivel de prácticas tributarias (0–1, 2–3, 4–6).
- **Origen:** SIAF (ingresos propios e ingreso del año) + SISMEPRE (cuestionario y clasificación A–G).
- **Granularidad / Frecuencia:** nivel de prácticas × año / anual, 2022–2025.
- **Meta:** que la autonomía suba con el nivel de prácticas dentro de cada clasificación.
- **Visual:** gráfico 3 (con el filtro A–G se ve dentro de cada grupo).
- **Interpretación:** si las municipalidades que gestionan mejor sus tributos dependen menos de transferencias. Es una asociación, no una causa: las de más recursos también pueden adoptar más prácticas.
- **Lectura (2024):** con 0–1 prácticas, la autonomía típica es de 7 %; con 2–3, de 14 %; con 4–6, de 29 %. Dentro de cada grupo la relación se mantiene: A 14 % → 22 % → 33 %; C 63 % → 81 % (de 2–3 a 4–6; con 0–1 hay una sola); E 9 % → 13 % → 19 %; G 3 % → 4 % → 13 %. En B no hay diferencia clara (6 % → 9 % → 6 %).
- **Acción (hipótesis):** promover las prácticas tributarias como parte de la meta del predial, priorizando las municipalidades de los grupos E y A, donde la diferencia es mayor.

### 2.4 Participación del impuesto predial en los ingresos propios
- **Fórmula:** Σ predial recaudado ÷ Σ ingresos propios, por clasificación A–G.
- **Origen:** SIAF (predial e ingresos propios) + SISMEPRE (clasificación A–G).
- **Granularidad / Frecuencia:** clasificación × año / anual.
- **Meta:** ≥ el año anterior.
- **Visual:** gráfico 4.
- **Interpretación:** cuánto depende lo propio del predial frente a arbitrios, tasas y otros cobros. Si es bajo, el predial tiene espacio para crecer.
- **Lectura (2024):** el predial es el 34 % de los ingresos propios. Las otras ciudades principales (D, 45 %) y Lima (C, 42 %) dependen más de él; en las provinciales no principales (B), el 20 %, y en los distritos rurales (G), solo el 17 %.
- **Acción (hipótesis):** en B y G, donde el predial pesa poco, priorizar el registro de predios y la actualización del catastro para ampliar la base tributaria.

### Fuentes por KPI

| KPI | SIAF | RENAMU | SISMEPRE |
| --- | --- | --- | --- |
| 2.1 Recaudación predial por trabajador | ✔ | ✔ | ✔ |
| 2.2 Adopción de prácticas tributarias según tamaño del equipo | | ✔ | ✔ |
| 2.3 Autonomía fiscal según prácticas de gestión | ✔ | | ✔ |
| 2.4 Participación del impuesto predial en los ingresos propios | ✔ | | ✔ |

---

## Dashboard 3 — Catastro y fiscalización predial

*¿Qué capacidad tienen las municipalidades para identificar y fiscalizar sus predios, y qué resultados obtienen de esa labor?*

**Filtros:** año · departamento · provincia · distrito · clasificación A–G.

### Diseño

| Zona | Visual | KPI |
| --- | --- | --- |
| Tarjeta | Predios fiscalizados (volumen anual) | Contexto |
| Tarjeta | Municipalidades fiscalizadoras (al menos un predio) | 3.1 (total) |
| Tarjeta | Cobertura de fiscalización (sobre los predios afectos) | 3.2 (total) |
| Gráfico 1 · Fiscalización y equipo | Barras por tamaño del equipo de rentas | 3.1 |
| Gráfico 2 · Deuda detectada | Columnas por clasificación A–G | 3.3 |
| Gráfico 3 · Carga de trabajo | Barras por clasificación A–G | 3.4 |
| Gráfico 4 · Brecha catastral | Mancuerna por A–G: tiene plan, la usa, tiene área (tres puntos unidos) | 3.5 |

### Resultados principales (2024)

| KPI | Total | Corte principal |
| --- | --- | --- |
| Predios fiscalizados | 221 779 predios | — |
| 3.1 Municipalidades fiscalizadoras | 48 % | Equipo de 0–1 personas: 24 % · de 15 o más: 88 % |
| 3.2 Cobertura de fiscalización | 3,6 % de los predios afectos | C 2,4 % · F 6,0 % |
| 3.3 Deuda generada respecto al predial | 7,1 % | B 2,4 % · C y F 9,2 % |
| 3.4 Predios por trabajador de rentas | 552 (mediana) | G 282 · C 712 |
| 3.5 Brecha catastral | 79 % tiene área · 43 % la usa · 3 % tiene plan | Uso: D 32 % · C 63 % |

### Contexto · Predios fiscalizados
- **Fórmula:** Σ predios fiscalizados en el año. Se excluyen las municipalidades que declaran más predios fiscalizados que afectos.
- **Origen:** SISMEPRE (cuestionario).
- **Granularidad / Frecuencia:** municipalidad × año / anual.
- **Meta:** no tiene; da la escala del dashboard.
- **Visual:** tarjeta.
- **Lectura:** 221 779 predios fiscalizados en 2024 (752 municipalidades; 13 se excluyen por atípicas).

### 3.1 Municipalidades que fiscalizan según tamaño del equipo
- **Fórmula:** n.º de municipalidades con al menos un predio fiscalizado ÷ n.º de municipalidades que respondieron, por tramo del equipo de rentas (0–1, 2–4, 5–14, 15 o más personas).
- **Origen:** SISMEPRE (predios fiscalizados) + RENAMU (equipo de rentas).
- **Granularidad / Frecuencia:** tramo × año / anual, 2022–2025.
- **Meta:** ≥ el año anterior.
- **Visual:** tarjeta (% total) · gráfico 1.
- **Interpretación:** si la municipalidad tiene capacidad para revisar sus predios, o solo cobra lo que el contribuyente declara.
- **Lectura (2024):** el 48 % fiscalizó al menos un predio. Con un equipo de 0–1 personas, el 24 %; de 2–4, el 35 %; de 5–14, el 64 %; de 15 o más, el 88 %. Por clasificación: C 93 % · A 86 % · D 74 % · B 49 % · E 40 % · F 32 % · G 21 %.
- **Acción (hipótesis):** en las municipalidades con equipos de 0–4 personas, promover la fiscalización conjunta con la municipalidad provincial o con convenios de apoyo técnico.

### 3.2 Cobertura de fiscalización por clasificación
- **Fórmula:** Σ predios fiscalizados ÷ Σ predios afectos al predial, por clasificación A–G. Se excluyen las municipalidades que declaran más predios fiscalizados que afectos (13 en 2024).
- **Origen:** SISMEPRE (cuestionario: predios fiscalizados; ESAT: predios afectos).
- **Granularidad / Frecuencia:** clasificación × año / anual, 2022–2025.
- **Meta:** ≥ el año anterior.
- **Visual:** tarjeta (total); el corte por A–G va en el tooltip.
- **Interpretación:** qué parte del padrón de predios se revisa en un año. Su inverso indica cuántos años tomaría revisar todos los predios.
- **Lectura (2024):** se fiscalizó el 3,6 % de los predios afectos (553 municipalidades con los dos datos): a ese ritmo, revisar todo el padrón tomaría unos 28 años. Por clasificación: C 2,4 % · G 3,1 % · B 3,5 % · E 3,6 % · A 4,0 % · D 4,7 % · F 6,0 %.
- **Acción (hipótesis):** priorizar la fiscalización de los predios de mayor valor y de las zonas con más construcciones nuevas, en lugar de revisar al azar.

### 3.3 Deuda generada respecto al predial
- **Fórmula:** Σ deuda de predial generada por fiscalización ÷ Σ predial recaudado, por clasificación A–G. Se excluyen las municipalidades con valores mayores a 100 % (16 casos atípicos).
- **Origen:** SISMEPRE (deuda generada por fiscalización) + SIAF (predial recaudado).
- **Granularidad / Frecuencia:** clasificación × año / anual, 2022–2025.
- **Meta:** no tiene; es de diagnóstico.
- **Visual:** gráfico 2.
- **Interpretación:** cuánta deuda nueva detecta la fiscalización, comparada con el tamaño del predial que se cobra. No es recuperación ni rendimiento: es deuda determinada, no necesariamente cobrada.
- **Lectura (2024):** la fiscalización determinó S/ 188 millones de deuda, el 7,1 % del predial recaudado (749 municipalidades). Por clasificación: B 2,4 % · A 3,8 % · E 4,1 % · G 4,3 % · D 7,0 % · C 9,2 % · F 9,2 %. En 2025 sube a 14,5 %.
- **Acción (hipótesis):** dar seguimiento a la cobranza de la deuda determinada (dashboard de cobranza), para que la fiscalización se convierta en recaudación.

### 3.4 Predios por trabajador de rentas
- **Fórmula:** mediana de (predios afectos ÷ equipo de rentas) de cada municipalidad, por clasificación A–G.
- **Origen:** SISMEPRE (ESAT: predios afectos) + RENAMU (equipo de rentas).
- **Granularidad / Frecuencia:** municipalidad × año / anual.
- **Meta:** ≤ la mediana nacional; por encima, el equipo difícilmente alcanza a fiscalizar.
- **Visual:** gráfico 3, con una línea en la mediana nacional.
- **Interpretación:** la carga de trabajo de la oficina de rentas.
- **Lectura (2024):** la mediana es de 552 predios por trabajador (636 municipalidades). Lima (C, 712), otras ciudades principales (D, 708) y los distritos mixtos (F, 670) tienen la mayor carga; los distritos rurales (G, 282) y las provinciales no principales (B, 369), la menor.
- **Acción (hipótesis):** en C, D y F, reforzar el equipo de rentas antes de ampliar el catastro, porque más predios sin más personal no se fiscalizan.

### 3.5 Brecha catastral por clasificación
- **Fórmula:** por clasificación A–G, tres porcentajes de municipalidades: (a) tiene un área de catastro, (b) usa el catastro en la gestión del predial, (c) tiene un plan de desarrollo catastral aprobado.
- **Origen:** SISMEPRE (cuestionario y clasificación A–G).
- **Granularidad / Frecuencia:** clasificación × año / anual, 2022–2025.
- **Meta:** que el uso (b) se acerque a la existencia del área (a).
- **Visual:** gráfico 4.
- **Interpretación:** la distancia entre tener un catastro y usarlo para cobrar el predial.
- **Lectura (2024):** el 79 % tiene área de catastro, pero solo el 43 % la usa para el predial (la mitad de las que la tienen) y apenas el 3 % tiene plan catastral. Por clasificación, el uso va de 32 % (D) a 63 % (C). Tener o usar el catastro no se asocia con más predial recaudado por predio: es un diagnóstico de capacidad, no una explicación del resultado.
- **Acción (hipótesis):** conectar el catastro existente con el padrón de rentas antes de invertir en nuevos levantamientos catastrales.

### Fuentes por KPI

| KPI | SIAF | RENAMU | SISMEPRE |
| --- | --- | --- | --- |
| 3.1 Municipalidades que fiscalizan según tamaño del equipo | | ✔ | ✔ |
| 3.2 Cobertura de fiscalización por clasificación | | | ✔ |
| 3.3 Deuda generada respecto al predial | ✔ | | ✔ |
| 3.4 Predios por trabajador de rentas | | ✔ | ✔ |
| 3.5 Brecha catastral por clasificación | | | ✔ |

---

## Dashboard 4 — Cobranza y morosidad del predial

*¿Qué tan grande es la deuda del impuesto predial, cuánto se logra cobrar y qué brechas hay en su recuperación?*

**Filtros:** año · departamento · provincia · distrito · clasificación A–G.

### Términos de este dashboard

| Término | Qué significa |
| --- | --- |
| **Emisión del predial** | Lo que la municipalidad *debía* cobrar de predial en el año, según su padrón de predios. Es la "meta" de cobro del año |
| **Cobranza del año** | Lo que se cobró en el año del predial de ese mismo año |
| **Deuda por cobrar (saldo)** | Predial de años anteriores que sigue sin pagarse al cierre del año. Es la morosidad acumulada |
| **Cobranza ordinaria** | El cobro normal: el contribuyente paga en caja, banco o internet |
| **Cobranza coactiva** | El cobro forzoso de la deuda: embargos de cuentas o bienes, a cargo de un ejecutor coactivo |
| **Área de ejecución coactiva** | La oficina de la municipalidad que hace la cobranza coactiva (RENAMU, `P33A`) |
| **Valores tributarios** | Documentos formales con los que la municipalidad exige el pago de una deuda (orden de pago o resolución de determinación). Sin ellos no puede pasar a la cobranza coactiva |
| **Pago en línea** | La municipalidad acepta el pago de tributos por internet (RENAMU, `P31_3`) |

### Diseño

| Zona | Visual | KPI |
| --- | --- | --- |
| Tarjeta | Deuda del predial por cobrar, con barra apilada ordinaria / coactiva | Contexto |
| Tarjeta | Cobranza respecto a la emisión del año | 4.1 (total) |
| Tarjeta | Deuda pendiente en meses de recaudación | 4.3 (mediana) |
| Gráfico 1 · Cobranza por grupo | Barras horizontales sobre una pista de 100 % (meta de largo plazo), con una marca en el año anterior | 4.1 |
| Gráfico 2 · Deuda atrasada | Mancuerna con y sin área coactiva: total y por clasificación A–G | 4.2 |
| Gráfico 3 · Tamaño de la deuda | Línea 2020–2025 (punto rojo si sube frente al año anterior) | 4.3 |
| Gráfico 4 · Gestión de la cobranza | Barras por tamaño del equipo de rentas | 4.4 |

### Resultados principales (2024)

| KPI | Total | Corte principal |
| --- | --- | --- |
| Deuda del predial por cobrar | S/ 1 230 millones (805 municipalidades) | 86 % en cobranza ordinaria y 14 % en coactiva |
| 4.1 Cobranza respecto a la emisión del año | 67 % | C 82 % · G 31 % |
| 4.2 Recuperación de la deuda atrasada | 59 % del saldo anterior | Con área coactiva 61 % · sin ella 38 % |
| 4.3 Deuda pendiente en meses | 5,6 meses (mediana) | C 4,0 · D 7,2 meses |
| 4.4 Emisión de valores de cobranza | 34 % de las municipalidades | Equipo de 0–1 personas: 5 % · de 15 o más: 89 % |

### Contexto · Deuda del predial por cobrar
- **Fórmula:** Σ saldo de predial por cobrar al cierre del año (ordinario + coactivo). Se excluyen las deudas de más de 10 veces lo emitido en el año (y mayores a S/ 1 millón).
- **Origen:** SISMEPRE (ESAT, formulario 3C).
- **Granularidad / Frecuencia:** municipalidad × año / anual.
- **Meta:** no tiene; da la escala del dashboard. Debajo se muestra la variación frente al año anterior.
- **Visual:** tarjeta.
- **Lectura:** S/ 1 230 millones de predial sin pagar al cierre de 2024, en 805 municipalidades: S/ 1 055 millones en cobranza ordinaria y S/ 175 millones en coactiva. En 2025 baja a S/ 983 millones, porque menos municipalidades informan el saldo (647).

### 4.1 Cobranza respecto a la emisión del año
- **Fórmula:** Σ cobranza del año (ordinaria + coactiva) ÷ Σ emisión del predial, por clasificación A–G. Solo municipalidades con los 12 meses de cobranza informados (`anio_completo`), sin valores atípicos en el ESAT (`SLV-F2-007`) y con una cobranza de hasta 10 veces lo emitido.
- **Origen:** SISMEPRE (ESAT: emisión y recaudación del año) + clasificación A–G. Como corte adicional en el tooltip: con y sin pago en línea (RENAMU).
- **Granularidad / Frecuencia:** clasificación × año / anual.
- **Meta:** ≥ el año anterior; a largo plazo, cerca de 100 %.
- **Visual:** tarjeta (total) · gráfico 1.
- **Interpretación:** relación entre lo cobrado del predial del año y lo emitido. No es la deuda que queda: la diferencia también puede deberse a vencimientos posteriores, anulaciones, descargos o a una emisión que no se actualizó durante el año.
- **Lectura (2024):** se cobró el 67 % de lo emitido (553 municipalidades con los 12 meses informados); en 2025, el 73 %. Lima (C) cobra el 82 %; las provinciales de ciudad principal (A), el 62 %; las provinciales no principales (B), el 58 %; las otras ciudades principales (D), el 57 %; y los distritos (E, F, G), apenas entre 31 % y 39 %. Las que tienen pago en línea cobran el 82 % y las que no, el 52 %; pero el pago en línea está casi solo en Lima (76 % de C lo tiene, frente a 0–11 % en los demás grupos), así que esa diferencia refleja sobre todo la clasificación.
- **Acción (hipótesis):** en los distritos (E, F, G), reforzar la emisión y entrega de cuponeras al inicio del año y los recordatorios antes del vencimiento.

### 4.2 Recuperación de la deuda atrasada según área coactiva
- **Fórmula:** Σ cobranza de deuda de años anteriores (ordinaria + coactiva) ÷ Σ deuda por cobrar al cierre del año anterior, con y sin área de ejecución coactiva. Solo municipalidades con los 12 meses de cobranza informados (`anio_completo`) y sin valores atípicos en el ESAT (`SLV-F2-007`) ni en el año ni en el anterior, de donde sale la deuda. Empieza en 2021, porque necesita el saldo del año anterior.
- **Origen:** SISMEPRE (ESAT: recaudación de años anteriores y saldos) + RENAMU (área de ejecución coactiva).
- **Granularidad / Frecuencia:** grupo (con o sin área) × año / anual.
- **Meta:** ≥ el año anterior.
- **Visual:** gráfico 2.
- **Interpretación:** de la deuda que venía de años anteriores, cuánto se logró cobrar en el año. Supone que la cobranza de años anteriores corresponde al saldo registrado al cierre del año previo; esa correspondencia se valida en Silver, porque puede haber ajustes, prescripciones o fraccionamientos entre periodos. La diferencia con y sin área coactiva es una asociación: no prueba que crear el área mejore la recuperación en esa magnitud.
- **Lectura (2024):** se recuperó el 59 % de la deuda que venía de 2023 (599 municipalidades). Las que tienen área coactiva recuperan el 61 % y las que no, el 38 %. Dentro de cada clasificación la diferencia es menor: en B, 44 % frente a 43 %; en D, 55 % frente a 52 %; en E, 39 % frente a 32 %.
- **Acción (hipótesis):** en las provinciales no principales (B) sin área coactiva, evaluar crear el área o firmar convenios con la provincial para cobrar la deuda atrasada.

### 4.3 Deuda pendiente en meses de recaudación por clasificación
- **Fórmula:** mediana de (deuda por cobrar al cierre ÷ predial recaudado en el año × 12) de cada municipalidad, por clasificación A–G. Sin valores atípicos en el ESAT (`SLV-F2-007`).
- **Origen:** SISMEPRE (ESAT: deuda por cobrar) + SIAF (predial recaudado).
- **Granularidad / Frecuencia:** municipalidad × año / anual.
- **Meta:** ≤ el año anterior.
- **Visual:** tarjeta (mediana nacional) · gráfico 3.
- **Interpretación:** cuántos meses de recaudación harían falta para cobrar toda la deuda acumulada. Permite comparar municipalidades grandes y pequeñas.
- **Lectura (2024):** la municipalidad típica arrastra una deuda equivalente a 5,6 meses de predial (801 municipalidades). Lima (C) tiene 4,0 meses; las provinciales no principales (B, 7,0) y las otras ciudades principales (D, 7,2), la mayor; los distritos rurales (G), la menor (2,1). Baja cada año desde 2020 (9,9 meses).
- **Acción (hipótesis):** en B y D, segmentar la deuda por antigüedad y monto, y priorizar la cobranza de los mayores deudores antes de que la deuda prescriba.

### 4.4 Emisión de valores de cobranza según tamaño del equipo
- **Fórmula:** n.º de municipalidades que emitieron valores tributarios en el año ÷ n.º de municipalidades que respondieron, por tramo del equipo de rentas (0–1, 2–4, 5–14, 15 o más personas).
- **Origen:** SISMEPRE (cuestionario) + RENAMU (equipo de rentas).
- **Granularidad / Frecuencia:** tramo × año / anual, 2022–2025.
- **Meta:** ≥ el año anterior.
- **Visual:** gráfico 4.
- **Interpretación:** si la municipalidad exige formalmente la deuda. Sin valores tributarios, la deuda no se puede cobrar por la vía coactiva y solo se espera el pago voluntario.
- **Lectura (2024):** solo el 34 % emitió valores tributarios. Con un equipo de 0–1 personas, el 5 %; de 2–4, el 14 %; de 5–14, el 51 %; de 15 o más, el 89 %.
- **Acción (hipótesis):** en las oficinas pequeñas, empezar por emitir órdenes de pago a los mayores deudores, que requieren poco personal y abren la puerta a la cobranza coactiva.

### Fuentes por KPI

| KPI | SIAF | RENAMU | SISMEPRE |
| --- | --- | --- | --- |
| 4.1 Cobranza respecto a la emisión del año | | ✔ (tooltip) | ✔ |
| 4.2 Recuperación de la deuda atrasada según área coactiva | | ✔ | ✔ |
| 4.3 Deuda pendiente en meses de recaudación por clasificación | ✔ | | ✔ |
| 4.4 Emisión de valores de cobranza según tamaño del equipo | | ✔ | ✔ |

---

## Dashboard 5 — Servicios municipales y arbitrios

*¿Qué servicios prestan las municipalidades, cuántas cobran por ellos y prestan más las que tienen más recursos?*

**Filtros:** año · departamento · provincia · distrito · clasificación A–G.

### Términos de este dashboard

| Término | Qué significa |
| --- | --- |
| **Arbitrio** | Tasa que la municipalidad cobra a los vecinos por un servicio: limpieza pública, serenazgo, parques y jardines. Es distinto del predial, que es un impuesto sobre la propiedad |
| **Serenazgo** | Servicio municipal de seguridad ciudadana (RENAMU: si lo presta y cuántos serenos tiene) |
| **Residuos recogidos** | Basura que la municipalidad recoge, en kilos por día (RENAMU); se lleva a toneladas al año (× 365 ÷ 1 000) |
| **Relleno sanitario** | Lugar preparado para disponer la basura sin contaminar; lo contrario es el botadero a cielo abierto |
| **Quintil de autonomía** | Las municipalidades se ordenan por su autonomía fiscal y se dividen en 5 grupos iguales: Q1 es el 20 % que menos genera por sí mismo y Q5 el 20 % que más genera |

### Diseño

| Zona | Visual | KPI |
| --- | --- | --- |
| Tarjeta | Arbitrios recaudados, con barra apilada limpieza / serenazgo / parques y jardines | Contexto (5.0, 5.0a, 5.0b) |
| Tarjeta | % que cobra arbitrio de limpieza | 5.1 (total) |
| Tarjeta | Recaudación de arbitrio de limpieza por tonelada (mediana) | 5.4 (total) |
| Gráfico 1 · ¿Cobran lo que prestan? | Mapa de calor A–G × servicio (limpieza, serenazgo, parques y jardines), con fila del total | 5.1 |
| Gráfico 2 · Servicios y recursos | Tres paneles de columnas Q1→Q5 (áreas verdes, serenazgo, relleno sanitario), con la brecha Q1–Q5 y la del año anterior | 5.2 |
| Gráfico 3 · Serenazgo | Piruleta por clasificación A–G con la mediana del Perú | 5.3 |
| Gráfico 4 · Limpieza pública | Columnas por clasificación A–G con la mediana del Perú | 5.4 |

### Resultados principales (2024)

| KPI | Total | Corte principal |
| --- | --- | --- |
| Arbitrios recaudados | S/ 1 822 millones | Limpieza S/ 909 · serenazgo S/ 538 · parques y jardines S/ 376 millones |
| 5.1 Municipalidades que cobran el servicio que prestan | Limpieza 34 % · serenazgo 27 % · parques y jardines 20 % | Limpieza: C 100 % · G 9 % |
| 5.2 Servicios según autonomía fiscal | — | Serenazgo: Q1 52 % · Q5 83 %; relleno sanitario: Q1 16 % · Q5 36 % |
| 5.3 Recaudación de arbitrio de serenazgo por sereno | S/ 4 450 al año (mediana) | G S/ 630 · C S/ 17 760 |
| 5.4 Recaudación de arbitrio de limpieza por tonelada | S/ 27 (mediana) | G S/ 6 · C S/ 130 |

### Contexto · Arbitrios recaudados
- **Fórmula:** Σ arbitrios de limpieza pública, serenazgo y parques y jardines recaudados, sin saldos de balance; debajo, la variación frente al año anterior (para el año en curso, contra los mismos meses).
- **Origen:** SIAF (clasificador de ingresos: arbitrios).
- **Granularidad / Frecuencia:** municipalidad × año × mes / mensual (total del año o acumulado al último mes).
- **Meta:** no tiene; da la escala del dashboard.
- **Visual:** tarjeta.
- **Lectura:** S/ 1 822 millones en 2024: S/ 909 millones de limpieza pública, S/ 538 millones de serenazgo y S/ 376 millones de parques y jardines. Los tres se comparan con el servicio prestado en el 5.1.

### 5.1 Municipalidades que cobran el servicio que prestan
- **Fórmula:** tres porcentajes, por clasificación A–G: (a) n.º de municipalidades con serenazgo que recaudan arbitrio de serenazgo ÷ n.º de municipalidades con serenazgo; (b) n.º de municipalidades que recogen residuos y recaudan arbitrio de limpieza ÷ n.º de municipalidades que recogen residuos; (c) n.º de municipalidades que conservan áreas verdes (plazas, parques, jardines, bermas o alamedas) y recaudan arbitrio de parques y jardines ÷ n.º de municipalidades que conservan áreas verdes.
- **Origen:** RENAMU (presta el servicio) + SIAF (recauda el arbitrio) + SISMEPRE (clasificación A–G).
- **Granularidad / Frecuencia:** clasificación × año / anual.
- **Meta:** ≥ el año anterior.
- **Visual:** tarjeta (limpieza, total) · gráfico 1.
- **Interpretación:** qué proporción de las municipalidades que prestan un servicio registra recaudación por el arbitrio correspondiente. No indica con qué se financia el servicio: el que no cobra arbitrio puede pagarlo con otros ingresos propios o con transferencias.
- **Lectura (2024):** de las 1 280 municipalidades con serenazgo, solo el 27 % cobra arbitrio por él; de las que recogen basura, el 34 % cobra arbitrio de limpieza. Serenazgo: C 100 % · A 89 % · D 84 % · B 30 % · E 23 % · F 7 % · G 5 %. Limpieza: C 100 % · A 99 % · D 95 % · B 72 % · E 37 % · F 21 % · G 9 %. Parques y jardines: de las 1 718 que cuidan áreas verdes, el 20 % cobra su arbitrio (C 100 % · A 80 % · D 73 % · B 35 % · E 18 % · F 6 % · G 3 %).
- **Acción (hipótesis):** en los distritos (E, F, G), aprobar o actualizar la ordenanza de arbitrios de limpieza, que es el servicio que casi todas ya prestan.

### 5.2 Servicios según autonomía fiscal
- **Fórmula:** % de municipalidades que prestan cada servicio (áreas verdes, serenazgo, relleno sanitario), por quintil de autonomía fiscal.
- **Origen:** RENAMU (servicios) + SIAF (autonomía fiscal).
- **Granularidad / Frecuencia:** quintil × año / anual.
- **Meta:** que la diferencia entre Q1 y Q5 se reduzca.
- **Visual:** gráfico 2.
- **Interpretación:** si las municipalidades que generan más recursos propios prestan más servicios. Es una asociación: las más autónomas también suelen ser las más urbanas.
- **Lectura (2024):** del quintil menos autónomo (Q1) al más autónomo (Q5): serenazgo de 52 % a 83 %; relleno sanitario de 16 % a 36 %; áreas verdes de 86 % a 93 %. Las áreas verdes las cuidan casi todas, tengan o no recursos. El relleno sanitario es el que más depende de los recursos: solo sube en el quintil más alto.
- **Cambio (2026-12-11):** áreas verdes reemplaza a oficina ambiental, que es una oficina y no un servicio, y no tiene un arbitrio propio.
- **Acción (hipótesis):** en las municipalidades de Q1 y Q2, priorizar la disposición de residuos mediante rellenos sanitarios compartidos entre varias municipalidades (mancomunidades).

### 5.3 Recaudación de arbitrio de serenazgo por sereno
- **Fórmula:** mediana de (arbitrio de serenazgo recaudado ÷ n.º de serenos) de cada municipalidad, por clasificación A–G. Solo entran las que tienen serenos y recaudan el arbitrio.
- **Origen:** SIAF (arbitrio de serenazgo) + RENAMU (serenos) + SISMEPRE (clasificación A–G).
- **Granularidad / Frecuencia:** municipalidad × año / anual.
- **Meta:** ≥ el año anterior dentro de cada clasificación.
- **Visual:** gráfico 3.
- **Interpretación:** cuánto arbitrio se recauda en relación con el tamaño del servicio de serenazgo. No es el financiamiento de cada sereno ni su productividad: no se conoce el costo del servicio, y el arbitrio depende de la tarifa aprobada y de cuántos vecinos la pagan.
- **Lectura (2024):** la municipalidad típica recauda S/ 4 450 al año de arbitrio de serenazgo por sereno (348 municipalidades). Lima (C) S/ 17 760 · D S/ 5 240 · A S/ 5 060 · E S/ 3 610 · B S/ 1 520 · F S/ 1 440 · G S/ 630.
- **Acción (hipótesis):** en las municipalidades muy por debajo de su grupo, revisar si la tarifa del arbitrio está desactualizada o si la morosidad es alta.

### 5.4 Recaudación de arbitrio de limpieza por tonelada recogida
- **Fórmula:** mediana de (arbitrio de limpieza recaudado ÷ toneladas de residuos recogidas al año) de cada municipalidad, por clasificación A–G. Toneladas al año = kg por día × 365 ÷ 1 000.
- **Origen:** SIAF (arbitrio de limpieza) + RENAMU (residuos recogidos) + SISMEPRE (clasificación A–G).
- **Granularidad / Frecuencia:** municipalidad × año / anual.
- **Meta:** ≥ el año anterior dentro de cada clasificación.
- **Visual:** tarjeta (mediana nacional) · gráfico 4.
- **Interpretación:** relación entre lo que se recauda y el volumen del servicio prestado. No es un costo unitario: no se sabe cuánto cuesta recoger una tonelada.
- **Lectura (2024):** la municipalidad típica recauda S/ 27 por tonelada recogida (629 municipalidades). Lima (C) S/ 130 · A S/ 48 · D S/ 32 · B S/ 24 · E S/ 23 · F S/ 12 · G S/ 6.
- **Acción (hipótesis):** en los grupos con valores bajos (F, G), estimar el costo del servicio para sustentar la actualización de la tarifa del arbitrio.

### Fuentes por KPI

| KPI | SIAF | RENAMU | SISMEPRE |
| --- | --- | --- | --- |
| 5.1 Municipalidades que cobran el servicio que prestan | ✔ | ✔ | ✔ |
| 5.2 Servicios según autonomía fiscal | ✔ | ✔ | |
| 5.3 Recaudación de arbitrio de serenazgo por sereno | ✔ | ✔ | ✔ |
| 5.4 Recaudación de arbitrio de limpieza por tonelada recogida | ✔ | ✔ | ✔ |

---

## Dashboard 6 — Digitalización y herramientas de gestión

*¿Qué herramientas digitales y de control usan las municipalidades, y cómo se relacionan con su capacidad de generar ingresos propios?*

**Filtros:** año · departamento · provincia · distrito · clasificación A–G · tipo (provincial / distrital).

### Términos de este dashboard

| Término | Qué significa |
| --- | --- |
| **Canal digital** | Medio por el que el vecino hace trámites o paga sin ir a la municipalidad (RENAMU). Se cuentan los **2 comparables** en 2020–2025: mesa de partes virtual y pago por página web. El pago por billetera digital o aplicativo móvil (Yape, Plin…) se muestra aparte: solo se pregunta desde 2023, y antes figura como "No se preguntó" |
| **Mesa de partes virtual** | Ventanilla en línea para presentar documentos y solicitudes |
| **Sistema de recaudación del MEF (SRTM)** | Sistema informático gratuito que el MEF ofrece a las municipalidades para registrar contribuyentes, emitir y cobrar tributos |
| **Licencia de edificación** | Permiso municipal para construir |
| **Verificación técnica** | Inspección que la municipalidad hace a una obra con licencia para comprobar que se construye según lo aprobado |
| **Quintil de autonomía** | Igual que en el Dashboard 5: Q1 es el 20 % de municipalidades que menos genera por sí mismo y Q5 el 20 % que más genera |

### Diseño

| Zona | Visual | KPI |
| --- | --- | --- |
| Tarjeta | Personal municipal, con barra apilada planilla / locación | Contexto (6.0, 6.0a, 6.0b) |
| Tarjeta | % con al menos un canal digital | 6.1 (total) |
| Tarjeta | % que usa el sistema de recaudación del MEF | 6.3 (total) |
| Gráfico 1 · Atención digital | Columnas agrupadas por quintil de autonomía: mesa de partes virtual, pago web y pago por billetera digital ("No se preguntó" en 2020–2022) | 6.1 |
| Gráfico 2 · Canales y autonomía | Escalera por número de canales comparables (0, 1, 2), con n.º de municipalidades | 6.2 |
| Gráfico 3 · Sistema del MEF | Barras sobre una pista de 100 % por A–G, con marca del año anterior | 6.3 |
| Gráfico 4 · Control de obras | Columnas por clasificación A–G con el total del Perú | 6.4 |

### Resultados principales (2024)

| KPI | Total | Corte principal |
| --- | --- | --- |
| Personal municipal | 193 743 en planilla · 140 765 por locación | Total 334 508 |
| 6.1 Digitalización de la atención según autonomía | 50 % con al menos un canal digital | Mesa de partes virtual: Q1 29 % · Q5 63 % |
| 6.2 Autonomía fiscal según canales digitales | — | 0 canales: 3,9 % · 2 canales: 66 % |
| 6.3 Uso del sistema de recaudación del MEF por clasificación | 16 % | Provinciales 35 % · distritales 14 % |
| 6.4 Verificación técnica de obras por clasificación | 44 % de las licencias otorgadas | A 38 % · C 67 % |

### Contexto · Personal municipal
- **Fórmula:** Σ personal de todas las municipalidades al 31 de diciembre, según el selector: en planilla (`P19D_T`), por locación (`P19A_1_T`) o total (planilla + locación); debajo, la variación frente al año anterior.
- **Origen:** RENAMU.
- **Granularidad / Frecuencia:** municipalidad × año / anual.
- **Meta:** no tiene; da la escala del dashboard.
- **Visual:** tarjeta con selector.
- **Lectura:** en 2024, 193 743 trabajadores en planilla y 140 765 por locación (334 508 en total). La locación es el 42 % del personal: en la municipalidad típica hay un locador por cada trabajador en planilla.

### 6.1 Digitalización de la atención según autonomía
- **Fórmula:** (a) tarjeta: n.º de municipalidades con al menos uno de los 2 canales comparables (mesa de partes virtual o pago web) ÷ n.º de municipalidades; (b) gráfico: % de municipalidades con cada canal (mesa de partes virtual, pago web y pago por billetera digital), por quintil de autonomía fiscal. La billetera solo se pregunta desde 2023; antes figura como "No se preguntó".
- **Origen:** RENAMU (canales digitales) + SIAF (autonomía fiscal).
- **Granularidad / Frecuencia:** quintil × año / anual.
- **Meta:** ≥ el año anterior; que la diferencia entre Q1 y Q5 se reduzca.
- **Visual:** tarjeta · gráfico 1.
- **Interpretación:** cuánto ha avanzado la atención en línea y si se concentra en las municipalidades con más recursos propios.
- **Lectura (2024):** el 50 % tiene al menos un canal digital comparable (52 % si se suma la billetera). Del quintil menos autónomo (Q1) al más autónomo (Q5): mesa de partes virtual de 29 % a 62 %; pago por billetera de 3 % a 21 %; pago web de 2 % a 14 %. Por clasificación (al menos un canal): C 95 % · A 89 % · D 79 % · B 79 % · E 43 % · F 42 % · G 40 %. En 2025 sube a 62 %.
- **Acción (hipótesis):** en las municipalidades de Q1 y Q2, empezar por la mesa de partes virtual, que es el canal más extendido y el de menor costo de implementación.

### 6.2 Autonomía fiscal según canales digitales
- **Fórmula:** mediana de la autonomía fiscal (propios ÷ ingreso del año) de las municipalidades, según cuántos de los 2 canales comparables tienen (0, 1, 2). La billetera no se cuenta: solo existe desde 2023 y movería a municipalidades de grupo sin que cambien.
- **Origen:** SIAF (autonomía fiscal) + RENAMU (canales digitales) + SISMEPRE (clasificación A–G, en el filtro).
- **Granularidad / Frecuencia:** n.º de canales × año / anual.
- **Meta:** no tiene; es un KPI de diagnóstico.
- **Visual:** gráfico 2.
- **Interpretación:** si las municipalidades que ofrecen más canales digitales generan una mayor parte de sus ingresos. Es una asociación, no un efecto: las que tienen más canales suelen ser urbanas y más grandes. Se lee con el filtro A–G.
- **Lectura (2024):** sin canales, la autonomía típica es de 3,9 % (954 municipalidades); con 1, de 7,2 % (878); con los 2, de 66 % (59, casi todas de Lima). Dentro de cada clasificación la relación es más débil: en E, 8 % → 10 % (y 37 % con 2, pero son solo 2 municipalidades); en D, 19 % → 20 % → 28 %; en A, 1 canal no sube (28 % → 19 %), pero con 2 sí (64 %).
- **Acción (hipótesis):** en los grupos D y E, acompañar la digitalización del pago con campañas para que los contribuyentes la usen.

### 6.3 Uso del sistema de recaudación del MEF por clasificación
- **Fórmula:** n.º de municipalidades que usan el sistema de recaudación del MEF ÷ n.º de municipalidades, por clasificación A–G.
- **Origen:** RENAMU (sistemas informáticos que usa) + SISMEPRE (clasificación A–G).
- **Granularidad / Frecuencia:** clasificación × año / anual.
- **Meta:** ≥ el año anterior en los grupos sin sistema propio (E, F, G).
- **Visual:** tarjeta (total) · gráfico 3.
- **Interpretación:** cuántas municipalidades aprovechan la herramienta gratuita del MEF para administrar sus tributos. Es un diagnóstico de adopción: en los datos no se observa que las que lo usan cobren más.
- **Lectura (2024):** el 16 % lo usa: provinciales 35 % y distritales 14 %. B 37 % · D 33 % · A 32 % · E 14 % · F 14 % · G 11 % · C 2 %. Lima (C) casi no lo usa porque tiene sistemas propios.
- **Acción (hipótesis):** en los grupos F y G, que entraron a la meta del predial en 2024, promover el sistema del MEF como alternativa a llevar el registro de contribuyentes en hojas de cálculo o en papel.

### 6.4 Verificación técnica de obras por clasificación
- **Fórmula:** Σ obras con verificación técnica ÷ Σ licencias de edificación otorgadas en el año, por clasificación A–G. Solo entran las municipalidades que otorgaron al menos una licencia. Las licencias son la suma de los 11 tipos de la pregunta 35 (`P35A_1` … `P35A_11`).
- **Origen:** RENAMU (licencias otorgadas `P35A_*` y obras verificadas `P36_2`) + SISMEPRE (clasificación A–G).
- **Por qué no `P36_1`:** el total de obras con licencia (`P36_1`) solo lo responden las municipalidades que sí verificaron. Las que dieron licencias y no verificaron ninguna quedaban fuera del denominador (281 municipalidades y 10 571 licencias en 2024), y el KPI salía 14–17 puntos más alto.
- **Granularidad / Frecuencia:** clasificación × año / anual.
- **Meta:** ≥ el año anterior.
- **Visual:** gráfico 4.
- **Interpretación:** qué parte de las obras autorizadas inspecciona la municipalidad para comprobar que se construyen según la licencia. Mide el uso de una herramienta de control urbano; no indica la calidad de las inspecciones.
- **Lectura (2024):** de las 52 876 licencias que otorgaron 1 072 municipalidades, se verificaron 23 076 obras: el **44 %**. Solo el 55 % de las municipalidades que dan licencias verificó al menos una obra. Por clasificación: C 67 % · F 50 % · G 45 % · B 43 % · D 42 % · E 39 % · A 38 %.
- **Acción (hipótesis):** en las municipalidades que otorgan licencias y no verifican ninguna obra (45 %), programar al menos la verificación de las obras de mayor tamaño.

### Fuentes por KPI

| KPI | SIAF | RENAMU | SISMEPRE |
| --- | --- | --- | --- |
| 6.1 Digitalización de la atención según autonomía | ✔ | ✔ | |
| 6.2 Autonomía fiscal según canales digitales | ✔ | ✔ | ✔ |
| 6.3 Uso del sistema de recaudación del MEF por clasificación | | ✔ | ✔ |
| 6.4 Verificación técnica de obras por clasificación | | ✔ | ✔ |

---

## Extra · Dashboard de auditoría — Calidad y consistencia de los datos

*¿Los datos de las tres fuentes están completos y son coherentes entre sí?*

Dashboard opcional. No analiza a las municipalidades: revisa si los datos que alimentan a los 6 dashboards son confiables.

**Filtros:** año · fuente · clasificación A–G · tipo de alerta.

### Términos de este dashboard

| Término | Qué significa |
| --- | --- |
| **Cobertura del cruce** | Cuántas municipalidades del SIAF se encuentran también en el RENAMU, en el SISMEPRE o en las tres, y pueden unirse por su código de ubicación (ubigeo) |
| **Universo esperado** | Municipalidades que deberían aparecer en una fuente. En el SISMEPRE son las que tienen clasificación A–G del Programa de Incentivos, no las 1 891 |
| **Concordancia** | Si dos fuentes dan el mismo valor cuando miden lo mismo (por ejemplo, el predial recaudado según el SIAF y según el SISMEPRE) |
| **Registro a revisar** | Valor que se sale de lo esperado, por ejemplo cobrar más del 100 % de lo emitido. No es necesariamente un error: se marca para confirmarlo con la fuente |
| **Correlación** | Mide de 0 a 1 qué tanto se mueven juntos dos datos; cerca de 1 significa que las dos fuentes coinciden |

### Diseño

| Zona | Visual | KPI |
| --- | --- | --- |
| Tarjeta | % de municipalidades presentes en las tres fuentes | A.1 (c) |
| Tarjeta | Concordancia del predial ESAT ÷ SIAF y n.º que difiere en más de 10 % | A.2, A.2b (total) |
| Tarjeta | N.º de registros a revisar | A.4 (total) |
| Gráfico 1 · Cobertura | Líneas 2020–2025: SIAF en el RENAMU, meta del predial en el ESAT y las tres fuentes | A.1 |
| Gráfico 2 · Concordancia del predial | Puntos por A–G sobre la banda de la meta (95–105 %); nota con las municipalidades que más difieren | A.2 |
| Gráfico 3 · Registros a revisar | Columnas apiladas 2020–2025: se quedan en el KPI / se excluyen | A.4 |
| Gráfico 4 · Estado del dato por fuente | Barras apiladas al 100 % (SIAF, RENAMU, ESAT, cuestionario): completo, incompleto, no informó. Nota con las respuestas al cuestionario | A.5 (nota) |
| Tabla · Registros a revisar | Los mismos del gráfico 3, uno por uno: qué reportó, contra qué se compara y si se excluye | A.4 |

Una segunda página, **Auditoría B · Recorrido del pipeline**, lee el modelo `aud_*` de Gold (no KPIs): tarjetas de última actualización, reglas que se cumplen, filas con alerta y en cuarentena; barras apiladas al 100 % del destino de cada fila de Bronze en Silver (usadas, fuera del período, fuera de alcance, repetidas, cuarentena); columnas apiladas de reglas por estado y capa; panel con las filas en cuarentena, lo que quedó fuera y cada tipo de alerta (cuántas, por qué pasa, qué se hizo y ejemplos); y la línea de tiempo de las ejecuciones de cada notebook. Filtro: fuente.

### Resultados principales (2024)

| KPI | Total | Corte principal |
| --- | --- | --- |
| A.1 Cobertura del cruce entre fuentes | 50 % en las tres fuentes (953 de 1 891) | RENAMU 100 % · ESAT 84 % de la meta del predial (953 de 1 131) |
| A.2 Concordancia del predial entre el ESAT y el SIAF | 99,9 % | S/ 2 757 frente a S/ 2 760 millones (706 municipalidades con el año completo) |
| A.3 Concordancia del equipo de rentas entre el SISMEPRE y el RENAMU | Correlación 0,91 | 718 municipalidades, sin las que tienen alerta |
| A.4 Registros a revisar | 135 | 97 se quedan · 38 se excluyen del KPI que distorsionan |
| A.5 Respuesta al cuestionario del SISMEPRE | 736 municipalidades | 2022: 406 · 2023: 521 · 2025: 765 |

### A.1 Cobertura del cruce entre fuentes
- **Fórmula:** tres medidas, por año: (a) n.º de municipalidades del SIAF que están en el RENAMU ÷ n.º de municipalidades del SIAF; (b) n.º de municipalidades de la meta del predial del año que están en el ESAT ÷ n.º de municipalidades de la meta del predial; (c) n.º de municipalidades del SIAF que están en las tres fuentes ÷ n.º de municipalidades del SIAF.
- **Origen:** SIAF + RENAMU + SISMEPRE.
- **Granularidad / Frecuencia:** fuente × año / anual.
- **Meta:** (a) 100 %; (b) ≥ el año anterior; (c) no tiene: depende del alcance de la meta del predial.
- **Visual:** tarjeta (c) · gráfico 1.
- **Interpretación:** (a) y (b) indican si faltan datos dentro del universo que cada fuente debería cubrir; (c) indica sobre cuántas municipalidades se calculan los KPIs que combinan las tres fuentes. Que el SISMEPRE no cubra a todas las municipalidades no significa que falten datos: muchas están fuera de su universo.
- **Lectura (2024):** (a) el RENAMU cubre al 99–100 % de las municipalidades todos los años. (b) El ESAT cubre al 84 % de las municipalidades de la meta del predial (953 de 1 131): todas las de A, C y D, el 92 % de B y entre 72 % y 87 % de los distritos E, F y G, que entraron a la meta en 2024. (c) El 50 % de las municipalidades está en las tres fuentes (50 % en 2025; 34 % en 2020–2022, cuando la meta era más chica).
- **Acción:** revisar los ubigeos y las unidades ejecutoras que no se emparejan, y definir en Silver qué municipalidades debían reportar al SISMEPRE cada año.

### A.2 Concordancia del predial entre el ESAT y el SIAF
- **Fórmula:** predial recaudado según el ESAT del SISMEPRE ÷ predial recaudado según el SIAF, por clasificación A–G; además, el n.º de municipalidades con una diferencia mayor al 10 %.
- **Origen:** SIAF + SISMEPRE (ESAT).
- **Granularidad / Frecuencia:** municipalidad × año / anual.
- **Meta:** entre 95 % y 105 %.
- **Visual:** gráfico 2.
- **Interpretación:** si la recaudación que la municipalidad reporta al MEF coincide con la que registra en su contabilidad.
- **Lectura (2024):** en las 706 municipalidades con los 12 meses informados, el ESAT suma S/ 2 757 millones y el SIAF, S/ 2 760 millones: coinciden en un 99,9 %. Aun así, 80 municipalidades difieren en más de 10 %; 2023 es el año que menos coincide (111 %), por una sola municipalidad: Guadalupito declara S/ 278 millones en el ESAT y S/ 0,4 millones en el SIAF; sin ella sería 99,9 %. No se excluye, porque el KPI mide justo esa diferencia.
- **Acción:** revisar las municipalidades con diferencias grandes antes de usar sus datos del ESAT en los Dashboards 3 y 4.

### A.3 Concordancia del equipo de rentas entre el SISMEPRE y el RENAMU
- **Fórmula:** correlación entre el n.º de trabajadores de rentas que declara cada municipalidad en el SISMEPRE y en el RENAMU.
- **Origen:** RENAMU + SISMEPRE.
- **Granularidad / Frecuencia:** año / anual.
- **Meta:** ≥ 0,9.
- **Visual:** no se muestra; queda en `fact_kpi`.
- **Interpretación:** si las dos fuentes describen el mismo equipo. Sustenta que se use el dato del RENAMU, que cubre a todas las municipalidades.
- **Lectura (2024):** correlación de 0,91 en 718 municipalidades, sin los registros con alerta (0,87–0,89 en 2022, 2023 y 2025). Con todos los registros salía 0,97 en 2024, pero en 2025 una municipalidad declara 2 480 trabajadores de rentas en el SISMEPRE (1 en el RENAMU) y bajaba la correlación a 0,34.
- **Acción:** revisar las municipalidades cuya diferencia entre fuentes sea mayor a 2 trabajadores.

### A.4 Registros a revisar
- **Fórmula:** n.º de casos con un valor fuera de lo esperado: la cobranza mayor que lo emitido y todos los casos atípicos de la tabla de Limitaciones. Los imposibles o muy improbables se excluyen del KPI que distorsionan; los demás se quedan.
- **Origen:** SIAF + SISMEPRE.
- **Granularidad / Frecuencia:** tipo de alerta × año / anual.
- **Meta:** ≤ el año anterior.
- **Visual:** tarjeta (total) · gráfico 3 · tabla.
- **Interpretación:** cuántos registros deben confirmarse con la fuente antes de calcular los KPIs. No todos son errores: se puede cobrar más de lo emitido si la emisión inicial no se actualizó o hubo pagos adelantados, y la fiscalización puede detectar deuda de varios años mayor al predial de un año. Por eso se revisan, no se eliminan automáticamente: del 4.1 solo salen las que cobran más de 10 veces lo emitido.
- **Lectura (2024):** 135 registros a revisar, de los que 38 se excluyen de algún KPI. Entre ellos, 101 municipalidades cobran más del 100 % de lo emitido (probablemente porque la emisión inicial no se actualizó durante el año; se puede comprobar con la emisión final del ESAT, formulario 3D, que existe desde 2023) y 16 declaran una deuda generada mayor a todo su predial (la mayor, 87 veces). Suben cada año: 24 en 2020, 137 en 2025.
- **Acción:** confirmar estos casos con la fuente; excluir solo los que resulten errores de registro y documentar la decisión.

### A.5 Respuesta al cuestionario del SISMEPRE
- **Fórmula:** n.º de municipalidades que respondieron las 6 preguntas de prácticas del cuestionario del SISMEPRE, por año.
- **Origen:** SISMEPRE.
- **Granularidad / Frecuencia:** año / anual.
- **Meta:** ≥ el año anterior.
- **Visual:** nota del gráfico 4.
- **Interpretación:** sobre cuántas municipalidades se calculan los KPIs de prácticas y fiscalización (2.2, 2.3, 3.1, 3.2 y 3.3). Si el grupo cambia mucho entre años, esos KPIs no se comparan directamente.
- **Lectura:** 406 municipalidades en 2022, 521 en 2023, 736 en 2024 y 765 en 2025.
- **Acción:** comparar entre años solo a las municipalidades que respondieron en ambos años.

### Fuentes por KPI

| KPI | SIAF | RENAMU | SISMEPRE |
| --- | --- | --- | --- |
| A.1 Cobertura del cruce entre fuentes | ✔ | ✔ | ✔ |
| A.2 Concordancia del predial entre el ESAT y el SIAF | ✔ | | ✔ |
| A.3 Concordancia del equipo de rentas entre el SISMEPRE y el RENAMU | | ✔ | ✔ |
| A.4 Registros a revisar | ✔ | | ✔ |
| A.5 Respuesta al cuestionario del SISMEPRE | | | ✔ |

---

## Limitaciones
- Los valores de este documento salen de `fact_kpi` (`data/gold/07_gold_kpis.ipynb`, 2026-12-10, con la clasificación del MEF que completa la del SISMEPRE). Los cortes por personal, meta del predial, quintil y prácticas usan el perfil de **cada año**; la clasificación A–G es una sola por municipalidad.
- El cuestionario del SISMEPRE lo responde un grupo distinto cada año (406 municipalidades en 2022, 521 en 2023, 736 en 2024, 765 en 2025), por lo que el % de prácticas no se compara directamente entre años.
- El equipo de rentas que declaran el SISMEPRE y el RENAMU coincide (correlación 0,91 en 718 municipalidades en 2024, sin los registros con alerta); se usa el del RENAMU porque cubre a todas las municipalidades.
- El cuestionario del SISMEPRE pregunta por el año anterior: los datos de fiscalización del año *t* salen de la aplicación *t + 1*. El de 2025 depende de la aplicación 2026, aún parcial.
- **Valores atípicos:** no se borran; se marcan con las reglas de la sección `atipicos` de `data/gold/kpis.yaml`, se listan en la Auditoría A y los KPIs que distorsionan los excluyen:

| Caso atípico | Se excluye de | Casos 2020–2025 |
| --- | --- | --- |
| Deuda de más de 10 veces lo emitido (y mayor a S/ 1 millón) | 4.0, 4.1, 4.2 y 4.3 | 6 |
| Emisión fuera de rango (`SLV-F2-007`) | 4.1, 4.2 y 4.3 | 15 |
| Cobranza de más de 10 veces lo emitido | 4.1 | 25 |
| Más predios fiscalizados que afectos | 3.0 y 3.2 | 40 |
| Deuda por fiscalización mayor que el predial | 3.3 | 71 |
| Equipo de rentas muy distinto al del RENAMU | A.3 | 1 |
| Recaudación del ESAT de más de 10 veces la del SIAF | ninguno (A.2 mide esa diferencia) | 1 |
| Montos incoherentes por devoluciones (SIAF) | ninguno (son devoluciones reales) | 8 |
| Ingresos corrientes negativos o sin dato (RENAMU) | ninguno (ningún KPI usa el dato) | 4 |

  Lo que más cambia al excluirlos: cobertura de fiscalización 2023 (5,7 → 2,9 %), recuperación de la deuda 2022 (41,3 → 52,7 %) y deuda por cobrar 2021 (S/ 1 103 → 890 millones).
- **Cuarentena:** 9 filas del cuestionario del SISMEPRE con comillas mal cerradas. Son respuestas de texto libre y ninguna alimenta un KPI (Auditoría B).
- El ESAT de 2020 no viene en su propia aplicación: lo informa la aplicación 2021 como total anual (644 municipalidades). La recuperación de la deuda atrasada (4.2) necesita el saldo del año anterior; para los grupos F y G, que entraron a la meta del predial en 2024, son pocas las municipalidades con ese dato antes de 2025.
- En 101 municipalidades (2024) la cobranza del año supera el 100 % de la emisión, probablemente porque la emisión inicial no se actualizó durante el año; por eso la cobranza se calcula como total (Σ ÷ Σ). La recaudación del ESAT coincide con el predial del SIAF (S/ 2 757 frente a S/ 2 760 millones en 2024, con el año completo).
- Los servicios del RENAMU (serenos, residuos recogidos) son declarados por cada municipalidad; los residuos se informan en kilos por día y se llevan a toneladas al año. No se dispone del costo de los servicios, por lo que no se puede medir cuánto de ese costo cubren los arbitrios.
- Los códigos del RENAMU que usan los KPIs se verificaron en las ediciones 2021–2026 (`data/silver/05a_silver_renamu_mapeo.ipynb`): tienen el mismo código y significado en todas. La excepción es el pago por billetera digital, que existe desde la edición 2024 (año 2023). Las preguntas de situación (canales, pago, área coactiva, sistema del MEF, oficina ambiental) se toman al levantar la encuesta y se asignan al año anterior.
- La meta del predial es la lista oficial del MEF (`entidad_estado` del SISMEPRE): 745 municipalidades en 2020–2022, 681 en 2023, 1 131 en 2024 y 1 169 en 2025.
- El canon no arrastrado (1.5) supone que el saldo de canon registrado en *t + 1* corresponde al canon disponible en *t*; depende de que la municipalidad incorpore su saldo al presupuesto. El valor de 2025 usa el saldo registrado en 2026, año aún parcial.
- No hay población: las comparaciones se hacen entre municipalidades del mismo grupo, no por habitante.

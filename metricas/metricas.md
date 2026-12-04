# Métricas: propuesta para los 6 dashboards

> **Estado:** propuesta revisada con la indicación del profesor: **cada métrica combina al menos dos fuentes en su fórmula**. Sale del inventario de fuentes (`01_inventario.ipynb`).
> Primero se acuerdan los dashboards y las métricas; después se ajustan Silver y Gold para calcularlas.
> **Prototipo con datos reales:** <https://claude.ai/artifact/9VXZAefHhbPXN8jkahvLBj> (privado; se comparte desde *Share*).

## Historia central

**¿Las municipalidades tienen la capacidad para generar y gestionar sus propios ingresos, y cómo se refleja eso en los servicios que prestan?**

- **SIAF** dice *cuánto* dinero hay y *de dónde* viene.
- **RENAMU** dice *con qué* cuenta la municipalidad (personal, equipamiento), *qué hace* (servicios) y *cuánto gasta*.
- **SISMEPRE** dice *cómo gestiona* su principal ingreso propio, el impuesto predial, y a qué *grupo* pertenece (clasificación A–G).

Ninguna fuente sola responde la pregunta. Por eso **todas las métricas son combinadas**: el dinero (SIAF) se divide entre la capacidad o el servicio (RENAMU), o se compara con lo que se debía cobrar (SISMEPRE).

## Las fuentes

| Fuente | Quién la publica | Qué trae | Período usado | Cómo se conecta |
| --- | --- | --- | --- | --- |
| **SIAF** — Presupuesto y ejecución de ingresos | MEF (Ministerio de Economía y Finanzas) | Presupuesto (PIA, PIM) y recaudación de cada entidad del Estado, por mes, fuente de financiamiento y clasificador de ingreso (incluye cada impuesto, arbitrio y derecho). Se usan solo las municipalidades del Gobierno Local (12,7 millones de filas de 15,2) | 2009–2026 (2026 hasta noviembre) | `ubigeo` (6 dígitos) y `sec_ejec` |
| **RENAMU** — Registro Nacional de Municipalidades | INEI | Encuesta anual a las ~1 890 municipalidades: personal, equipamiento, administración tributaria, licencias, servicios (serenazgo, residuos, programas sociales…) y finanzas declaradas (ingresos y gastos) | Ediciones 2020–2026 (describen 2019–2025). Las finanzas, desde 2009 | `ubigeo` |
| **SISMEPRE** — Seguimiento de la meta del impuesto predial | MEF | Gestión del predial de las municipalidades con meta (ESAT): emisión, recaudación ordinaria y coactiva, saldos por cobrar, predios; y la **clasificación A–G** del Programa de Incentivos | 2013–2026; clasificación A–G desde 2019 (1 449 municipalidades) | `sec_ejec` → `ubigeo` |

Las tres se cruzan por **municipalidad (`ubigeo`) + año del dato**. En el SIAF y el RENAMU coinciden el 99–100 % de las municipalidades. El SISMEPRE solo incluye a las que tienen meta del predial: en 2024, 656 con emisión mayor que cero y 742 con saldos (de 1 891).

## Glosario

| Término | Significado |
| --- | --- |
| **Métrica combinada** | Métrica cuya fórmula usa datos de dos o más fuentes: por ejemplo, un monto del SIAF dividido entre una cantidad del RENAMU |
| **Tarjeta de contexto** | Cifra de una sola fuente (p. ej., el recaudado total) que se muestra para dar escala. No cuenta como métrica del dashboard |
| **PIA** | Presupuesto Institucional de Apertura: el presupuesto aprobado al inicio del año |
| **PIM** | Presupuesto Institucional Modificado: el presupuesto final, con las modificaciones del año |
| **Recaudado** | Lo que efectivamente ingresó en el año (SIAF) |
| **Gasto declarado** | Lo que la municipalidad dice al RENAMU que gastó en el año: corriente, de capital (inversión) y servicio de la deuda |
| **Rubro** | Fuente específica del dinero en el SIAF: 07 FONCOMUN, 08 impuestos municipales, 09 recursos directamente recaudados, 13 donaciones y transferencias, 18 canon y regalías, 19 crédito |
| **Ingresos propios** | Lo que genera la propia municipalidad: rubros 08 + 09 (impuestos, tasas, arbitrios, derechos, venta de servicios) |
| **Transferencias** | Lo que recibe del Estado: rubros 07 + 13 + 18 |
| **FONCOMUN** | Fondo de Compensación Municipal: transferencia del gobierno nacional a todas las municipalidades |
| **Canon y regalías** | Parte de los ingresos del Estado por la explotación de recursos naturales (minería, gas, petróleo) que se transfiere a la zona donde se explotan. Por ley debe destinarse sobre todo a inversión |
| **Autonomía fiscal** | Ingresos propios ÷ recaudado total. Mide cuánto depende la municipalidad de sí misma |
| **Impuesto predial** | Impuesto anual sobre el valor de los predios (casas, terrenos). Es el principal ingreso propio que la municipalidad administra |
| **Emisión del predial** | Lo que la municipalidad *debía* cobrar de predial en el año, según su padrón (ESAT, formulario 3A) |
| **Saldo por cobrar** | Deuda de predial acumulada que sigue sin pagarse al cierre del año (ESAT, formulario 3C) |
| **ESAT** | Estadística de la administración tributaria del SISMEPRE: emisión, recaudación y saldos del predial, por municipalidad |
| **Arbitrios** | Tasas que cobra la municipalidad por servicios: limpieza pública, serenazgo, parques y jardines. En el SIAF aparecen por separado en el clasificador |
| **Área de ejecución coactiva** | Oficina que cobra la deuda tributaria por la vía forzosa (embargos). RENAMU, pregunta `P33A` |
| **Licencia de edificación** | Permiso municipal para construir. El RENAMU cuenta cuántas otorgó (`P35A_*`) y el SIAF, cuánto se cobró por ellas |
| **Clasificación A–G** | Tipos de municipalidad del Programa de Incentivos del MEF: A–B provinciales (de ciudades principales o no), C Lima Metropolitana, D otras ciudades principales, E–G distritos con ≥ 60 %, 30–60 % y < 30 % de población urbana |
| **Ubigeo** | Código de 6 dígitos del distrito (2 de departamento + 2 de provincia + 2 de distrito). Es la llave para cruzar las fuentes |
| **Año del dato** | El año que describe la información. La edición 2025 del RENAMU describe 2024 |
| **Mediana del grupo** | El valor del medio de las municipalidades de la misma clasificación A–G. Se usa para comparar con pares parecidos |
| **Percentil** | Posición dentro del grupo: percentil 90 = mejor que el 90 % de su grupo; 50 = la mediana |
| **Quintil** | Cada uno de los 5 grupos iguales en que se dividen las municipalidades al ordenarlas por un valor (Q1 = el 20 % más bajo) |

## Resultados principales (prototipo)

Cifras del prototipo, calculadas con datos reales de 2024 (año del dato). Las que usan el RENAMU 2025 o el SISMEPRE son **preliminares**, porque esas fuentes todavía no pasaron por Silver.

| Tema | Resultado | Fuentes |
| --- | --- | --- |
| Dinero frente al gasto | Lo recaudado cubre el **114 %** del gasto declarado en 2024 (117 % en 2019; 127 % en 2021); el margen se achica año a año y en 2025 es **106 %** | SIAF ÷ RENAMU |
| Ejecución del gasto | Las municipalidades gastan el **94 %** de su PIM (2024), frente a **77–82 %** en 2019–2022 | RENAMU ÷ SIAF |
| Lo propio no paga la operación | Los ingresos propios cubren el **56 %** del gasto corriente nacional (2024), pero la municipalidad típica cubre solo el **13 %**: Lima (C) el 88 %, las rurales (G) el 8 % | SIAF ÷ RENAMU |
| Dinero por trabajador | La municipalidad rural (G) tiene **S/ 359 mil** de recaudado por trabajador y Lima (C), **S/ 150 mil**; pero en ingresos propios por trabajador Lima genera **S/ 103 mil** y la rural **S/ 12,6 mil**: la rural tiene dinero, pero transferido | SIAF ÷ RENAMU |
| Canon por trabajador | Ancash (S/ 299 mil), Moquegua (S/ 296 mil) y Arequipa (S/ 240 mil) reciben más canon por trabajador; Lambayeque y Amazonas, menos de S/ 7 mil (medianas) | SIAF ÷ RENAMU |
| Capacidad tributaria | En los distritos urbanos (E), tener personal de rentas va con más autonomía (**10,9 %** frente a **4,9 %**) | SIAF × RENAMU |
| Cobranza del predial | La municipalidad típica recauda el **93 %** de lo que emite y arrastra una deuda equivalente a **5,3 meses** de predial; en Lima (C), 4 meses | SIAF ÷ SISMEPRE |
| Coactiva | Las que tienen área coactiva **no** cobran mejor (p. ej. F: 70 % frente a 93 %): el área suele crearse donde ya hay mucha deuda | SIAF ÷ SISMEPRE × RENAMU |
| Servicios | La municipalidad típica cobra **S/ 4 450** de arbitrio de serenazgo por sereno al año, **S/ 27** de arbitrio de limpieza por tonelada recogida y **S/ 240** por licencia de edificación; en Lima (C), S/ 17 756, S/ 130 y S/ 780 | SIAF ÷ RENAMU |
| Consistencia entre fuentes | El ingreso total que declaran las municipalidades al RENAMU coincide con el recaudado del SIAF a menos del **0,6 %** en cada categoría | RENAMU vs. SIAF |

## Limitaciones

- **Sin población:** no hay métricas por habitante. Se compara entre municipalidades del mismo tipo (A–G), por trabajador o por unidad de servicio (sereno, tonelada, licencia).
- **RENAMU por declaración:** lo informa cada municipalidad. Algunas preguntas solo las responde quien tiene el servicio; una celda vacía puede significar "no tiene".
- **SISMEPRE parcial:** solo cubre a las municipalidades con meta del predial (656 con emisión en 2024, el 35 %), y su ESAT no tiene datos en 2020. El número de formulario cambia de significado según el año de aplicación: se identifica por la abreviatura (3A, 3B, 3C).
- **Cobertura de cada cruce:** las métricas por unidad solo se calculan donde existen las dos partes (p. ej., 348 municipalidades cobran arbitrio de serenazgo y tienen serenos). Cada gráfico indica cuántas municipalidades entran (n).
- **Tasa de cobranza > 100 %:** el predial del SIAF incluye lo cobrado de deuda de años anteriores, así que puede superar la emisión del año.
- **2026 es parcial** (hasta noviembre en el SIAF) y el RENAMU 2026 describe 2025.

## Cómo se arma cada métrica

| Parte | Qué es |
| --- | --- |
| Pregunta | Qué decisión ayuda a tomar |
| Fórmula | Numerador ÷ denominador, o una métrica comparada entre segmentos. **Al menos dos fuentes** |
| Fuentes | De qué fuente sale cada parte (S = SIAF, R = RENAMU, M = SISMEPRE) |
| Grano | A qué nivel se calcula (municipalidad × año del dato, salvo que se diga otra cosa) |
| Lectura | Qué significa un valor alto o bajo |

Tres formas de combinar:

1. **Cociente entre fuentes:** S ÷ R, R ÷ S, S ÷ M o M ÷ R (p. ej., predial del SIAF ÷ emisión del SISMEPRE).
2. **Segmentación:** una métrica de una fuente comparada según una característica de otra (p. ej., autonomía del SIAF *con* vs. *sin* personal de rentas del RENAMU). Se lee como **brecha** (diferencia entre los dos grupos).
3. **Comparación con el grupo:** el valor de la municipalidad frente a la mediana de su clasificación A–G del SISMEPRE.

## Reglas comunes

- **Período:** las series nacionales van de 2019 a 2025 (las finanzas del RENAMU, por año del dato); los cruces por municipalidad, de 2020 a 2025 (el prototipo usa 2024, el último año completo con RENAMU y ESAT). 2026 es año parcial: se marca o se excluye.
- **Año del dato:** la edición *N* del RENAMU describe el año *N − 1*. Se cruza con el SIAF y el ESAT del año *N − 1*.
- **Cruce:** por `ubigeo` + año (el SISMEPRE, por `sec_ejec` → `ubigeo`).
- **PIA y PIM siempre anuales** (suma de los meses).
- **Medianas por grupo:** las métricas por municipalidad se resumen con la **mediana** de su clasificación A–G (no el promedio, porque Lima y unas pocas ciudades distorsionan). Las series nacionales usan totales (Σ numerador ÷ Σ denominador).
- **Denominador cero o vacío:** la municipalidad no entra en esa métrica (no se cuenta como 0).
- **Filtros en todos los dashboards:** año, departamento → provincia → distrito, tipo de municipalidad y clasificación A–G.

---

## Dashboard 1 — Panorama financiero

*¿Cómo están las municipalidades y les alcanza el dinero?*

**Resumen del dashboard:** **8 métricas**, 4 en tarjetas (KPI) y 4 en gráficos. Cada gráfico es una métrica con su propio nombre, aunque dibuje varias series.

| N.º | Métrica | Visual | Fuentes |
| --- | --- | --- | --- |
| 1 | Recaudado | Tarjeta | SIAF |
| 2 | % de ejecución del ingreso | Tarjeta | SIAF (real frente a presupuesto) |
| 3 | Cobertura del gasto | Tarjeta | SIAF + RENAMU |
| 4 | Variación interanual del recaudado | Tarjeta | SIAF + dimensión fecha |
| 5 | Evolución de ingresos y gasto | Líneas (PIM, recaudado y gasto por año) | SIAF + RENAMU |
| 6 | Desempeño financiero por departamento | Mapa + ranking con selector | SIAF + RENAMU |
| 7 | Municipalidades en déficit | Columnas por A–G | SIAF + RENAMU + SISMEPRE |
| 8 | Estructura de financiamiento | Columnas apiladas al 100 % por A–G | SIAF + SISMEPRE |

**Filtros (arriba, afectan a todo el dashboard):** año · departamento → provincia → distrito · tipo de municipalidad (provincial / distrital) · clasificación A–G.

Cada métrica usa la misma ficha que los KPI del parcial: fórmula, meta, origen (las tablas que se cruzan), frecuencia, visual, lectura y acción.

### Métricas en tarjetas (KPI)

**Métrica 1 · Recaudado**
- **Fórmula:** Σ `monto_recaudado`.
- **Meta:** — (da la escala del dashboard; se lee junto con la variación).
- **Origen:** SIAF + dimensión fecha.
- **Frecuencia:** mensual / anual.
- **Visual:** tarjeta.
- **Lectura:** en 2025 las municipalidades recaudaron **S/ 46 161 millones**, 2,5 veces lo de 2009 (S/ 18 497 millones).
- **Acción (hipótesis):** usarlo como referencia del tamaño del sistema; las decisiones salen de las métricas 2 a 8.

**Métrica 2 · % de ejecución del ingreso**
- **Fórmula:** recaudado ÷ PIM.
- **Meta:** ≥ 100 % (el PIM hace de meta, como GoalsHyM en el parcial).
- **Origen:** SIAF (lo recaudado frente a lo presupuestado).
- **Frecuencia:** anual.
- **Visual:** tarjeta.
- **Lectura:** **106,8 %** en 2025: se recaudó más de lo previsto. Desde 2023 se supera el 100 %; en 2019 era 95 %.
- **Acción (hipótesis):** si se supera la meta cada año, el PIM está subestimado; ajustar la programación de ingresos para no dejar recursos sin asignar.

**Métrica 3 · Cobertura del gasto**
- **Fórmula:** recaudado ÷ gasto total declarado.
- **Meta:** ≥ 100 %.
- **Origen:** SIAF + RENAMU (finanzas), cruzados por `ubigeo` + año del dato.
- **Frecuencia:** anual.
- **Visual:** tarjeta.
- **Lectura:** **106,3 %** en 2025: lo que entra todavía alcanza para lo que se gasta, pero el margen era de 27 puntos en 2021.
- **Acción (hipótesis):** vigilar las municipalidades que bajan de 100 % (métrica 7) antes de que acumulen déficit.

**Métrica 4 · Variación interanual del recaudado**
- **Fórmula:** (recaudado *t* − recaudado *t − 1*) ÷ recaudado *t − 1*.
- **Meta:** > 0 %.
- **Origen:** SIAF + dimensión fecha.
- **Frecuencia:** anual.
- **Visual:** tarjeta con flecha verde o roja.
- **Lectura:** **+2,7 %** en 2025, menos que en 2024 (+5,6 %); en 2023 cayó (−6,9 %), sobre todo porque entró menos crédito (rubro 19: −S/ 2 697 millones).
- **Acción (hipótesis):** si la variación se acerca a 0 % mientras el gasto sigue creciendo, la cobertura del gasto bajará de 100 %.

### Métricas en gráficos

**Métrica 5 · Evolución de ingresos y gasto**
- **Qué muestra:** tres series por año en un solo gráfico: PIM (lo presupuestado), recaudado (lo que entró) y gasto declarado (lo que salió). La distancia entre recaudado y gasto es la cobertura (métrica 3) a lo largo del tiempo.
- **Fórmula:** Σ PIM, Σ recaudado (SIAF) y Σ gasto total declarado (RENAMU), por año del dato.
- **Meta:** recaudado ≥ gasto (cobertura ≥ 100 %).
- **Origen:** SIAF + RENAMU (finanzas) + dimensión fecha.
- **Frecuencia:** anual, 2019–2025.
- **Visual:** líneas.
- **Lectura:** lo que entra todavía alcanza, pero el margen se achica: la cobertura pasó de **127 %** (2021) a **106 %** (2025), porque el gasto crece más rápido que lo recaudado.
- **Acción (hipótesis):** si la brecha sigue cerrándose, priorizar el gasto comprometido y no abrir nuevos proyectos sin una fuente de financiamiento segura.

**Métrica 6 · Desempeño financiero por departamento**
- **Qué muestra:** una de tres medidas, a elección del usuario, por departamento.
- **Fórmula:** según el selector: cobertura del gasto (Σ recaudado ÷ Σ gasto declarado), % de ejecución (Σ recaudado ÷ Σ PIM) o recaudado por trabajador (Σ recaudado ÷ Σ personal).
- **Meta:** cobertura y ejecución ≥ 100 %.
- **Origen:** SIAF + RENAMU, agrupados por los 2 primeros dígitos del `ubigeo`.
- **Frecuencia:** anual (el prototipo muestra 2024).
- **Visual:** mapa coroplético + ranking en barras, con selector de métrica.
- **Lectura:** en 2024, San Martín (**58 %**) y Amazonas (**59 %**) cubren poco más de la mitad de su gasto con lo recaudado; Áncash (**152 %**) y Arequipa (**150 %**), con canon, recaudan mucho más de lo que gastan.
- **Acción (hipótesis):** en los departamentos con cobertura baja, revisar si el gasto se financia con saldos de años anteriores; en los de cobertura alta, revisar por qué no se ejecuta el dinero.
- **Valores de referencia de las otras opciones (2024):**
  - **% de ejecución:** de **89 %** (Tumbes) a **125 %** (Arequipa).
  - **Recaudado por trabajador:** de **S/ 130 mil** (Lambayeque) a **S/ 599 mil** (Áncash); el promedio nacional es S/ 231 mil.
- **En Power BI:** el selector se hace con un **parámetro de campo** (*Modelado → Nuevo parámetro → Campos*) que agrupa las tres medidas. El parámetro va en el mapa y en el ranking, y su segmentador cambia los dos gráficos a la vez. Cada medida lleva su propio formato (% o S/).
  - **Mapa recomendado:** el mapa de formas (*Shape map*), con el TopoJSON de los departamentos. Se obtiene convirtiendo `metricas/prototipo/datos/departamentos_peru.json` en mapshaper.org, y hay que activar el visual en *Opciones → Características en versión preliminar*.
  - **Alternativa:** el mapa de Azure con capa de relleno. No usar el mapa coroplético clásico (*Filled map*): Microsoft lo está retirando.
  - **Plan B:** si el selector da problemas, dejar solo la cobertura del gasto en el mapa.

**Métrica 7 · Municipalidades en déficit**
- **Qué muestra:** cuántas municipalidades gastan más de lo que les entra, por clasificación A–G.
- **Fórmula:** n.º de municipalidades con cobertura del gasto < 100 % ÷ n.º de municipalidades del grupo.
- **Meta:** lo más cerca posible de 0 %.
- **Origen:** SIAF + RENAMU + SISMEPRE (la clasificación A–G como dimensión).
- **Frecuencia:** anual (2024).
- **Visual:** columnas por A–G.
- **Lectura:** el **44 %** de las municipalidades gasta más de lo que recauda en el año. Las más afectadas son las provinciales que no son ciudad principal (B, **60 %**); las menos, las otras ciudades principales (D, **30 %**).
- **Acción (hipótesis):** enfocar la asistencia técnica en programación presupuestal en el grupo B.

**Métrica 8 · Estructura de financiamiento**
- **Qué muestra:** de dónde viene el dinero de cada clasificación A–G.
- **Fórmula:** recaudado de cada fuente ÷ recaudado total del grupo. Fuentes: propios (rubros 08 + 09), FONCOMUN (07), canon y regalías (18), donaciones y transferencias (13), crédito (19).
- **Meta:** — (composición; se compara contra el año anterior).
- **Origen:** SIAF + SISMEPRE (la clasificación A–G como dimensión).
- **Frecuencia:** anual (2024).
- **Visual:** columnas apiladas al 100 %.
- **Lectura:** Lima Metropolitana (C) se financia en un **76 %** con recursos propios; en los distritos rurales (G), el **67 %** viene del canon y solo el **4 %** es propio.
- **Acción (hipótesis):** en los grupos que dependen del canon, crear reservas para los años en que baja el precio de los minerales y fortalecer la recaudación propia.

*Antes estaban en este dashboard:*
- *Canon convertido en inversión* pasa al dashboard 2.
- *Ejecución del gasto* se retira: la línea de gasto de la métrica 5 ya cubre esa lectura.

## Dashboard 2 — Autonomía vs. dependencia

*¿Quién puede sostenerse con lo que genera?*

**Resumen del dashboard:** **8 métricas**, 4 en tarjetas (KPI) y 4 en gráficos.

| N.º | Métrica | Visual | Fuentes |
| --- | --- | --- | --- |
| 1 | % de autonomía fiscal | Tarjeta | SIAF |
| 2 | % de dependencia de transferencias | Tarjeta | SIAF |
| 3 | % del gasto corriente cubierto con ingresos propios | Tarjeta | SIAF + RENAMU |
| 4 | Crecimiento de los ingresos propios frente al recaudado | Tarjeta | SIAF + dimensión fecha |
| 5 | Evolución de la autonomía y del autosostenimiento | Líneas, 2019–2025 | SIAF + RENAMU |
| 6 | % del gasto corriente cubierto con ingresos propios, por clasificación A–G | Columnas por A–G | SIAF + RENAMU + SISMEPRE |
| 7 | % de municipalidades con más autonomía que su clasificación, por departamento | Barras por departamento (50 % de referencia) | SIAF + SISMEPRE |
| 8 | % del canon convertido en inversión | Columnas por año (100 % de referencia) | SIAF + RENAMU |

**Filtros (arriba, afectan a todo el dashboard):** año · departamento → provincia → distrito · tipo de municipalidad (provincial / distrital) · clasificación A–G.

**Definiciones que usa este dashboard:**
- **Ingresos propios:** rubros 08 (impuestos municipales) + 09 (recursos directamente recaudados) del SIAF.
- **Transferencias:** rubros 07 (FONCOMUN) + 13 (donaciones y transferencias) + 18 (canon, sobrecanon y regalías).
- **Gasto corriente:** gasto total declarado al RENAMU − gasto de capital (planilla, bienes y servicios, la operación diaria).
- El resto del recaudado es crédito (rubro 19), por eso autonomía + dependencia no suman 100 %.

### Métricas en tarjetas (KPI)

**Métrica 1 · % de autonomía fiscal**
- **Fórmula:** ingresos propios ÷ recaudado.
- **Meta:** ≥ el año anterior (que la autonomía no retroceda).
- **Origen:** SIAF + dimensión fecha.
- **Frecuencia:** anual.
- **Visual:** tarjeta con el valor del año anterior debajo.
- **Lectura:** **25,2 %** en 2025, frente a 23,4 % en 2024: cumple la meta. De cada S/ 4 que entran, S/ 1 lo generan las propias municipalidades.
- **Acción (hipótesis):** sostener lo que hizo crecer los propios en 2024–2025 (predial y arbitrios, dashboard 4) para que la autonomía siga subiendo aunque baje el canon.

**Métrica 2 · % de dependencia de transferencias**
- **Fórmula:** (FONCOMUN + donaciones y transferencias + canon y regalías) ÷ recaudado.
- **Meta:** ≤ el año anterior.
- **Origen:** SIAF + dimensión fecha.
- **Frecuencia:** anual.
- **Visual:** tarjeta con el valor del año anterior debajo.
- **Lectura:** **64,5 %** en 2025, frente a 69,2 % en 2024: cumple la meta. Aun así, casi dos de cada tres soles vienen del gobierno central o del canon; solo el canon es el **38 %**.
- **Acción (hipótesis):** las municipalidades que dependen del canon deben planificar con escenarios de caída del precio de los minerales.

**Métrica 3 · % del gasto corriente cubierto con ingresos propios**
- **Fórmula:** ingresos propios ÷ gasto corriente declarado.
- **Meta:** ≥ 100 % (pagar la operación diaria con lo que se genera es "sostenerse").
- **Origen:** SIAF + RENAMU (finanzas), cruzados por `ubigeo` + año del dato.
- **Frecuencia:** anual.
- **Visual:** tarjeta con indicador de meta.
- **Lectura:** **57,8 %** en 2025 en el total nacional: no cumple. Y el total lo arrastran las grandes; la municipalidad típica (mediana) cubre solo el **13 %**, y apenas el **4 %** de las municipalidades llega al 100 % (datos 2024).
- **Acción (hipótesis):** no comprometer gasto corriente nuevo (planilla) financiado con transferencias, porque no es seguro que lleguen cada año.

**Métrica 4 · Crecimiento de los ingresos propios frente al recaudado**
- **Fórmula:** variación interanual de los ingresos propios, comparada con la variación interanual del recaudado total.
- **Meta:** variación de los propios > variación del recaudado (así la autonomía sube).
- **Origen:** SIAF + dimensión fecha.
- **Frecuencia:** anual.
- **Visual:** tarjeta con las dos variaciones (propios en grande, recaudado debajo).
- **Lectura:** en 2025 los propios crecieron **+10,4 %** y el recaudado **+2,7 %**: cumple. En 2024 también (+15,4 % frente a +5,6 %); en 2020 no (−9,9 %, pandemia).
- **Acción (hipótesis):** si la variación de los propios cae por debajo de la del total, revisar la cobranza del predial y los arbitrios antes de que la autonomía retroceda.

### Métricas en gráficos

**Métrica 5 · Evolución de la autonomía y del autosostenimiento**
- **Qué muestra:** dos series por año: el % de autonomía fiscal (métrica 1) y el % del gasto corriente cubierto con ingresos propios (métrica 3).
- **Fórmula:** propios ÷ recaudado (SIAF); propios ÷ gasto corriente declarado (SIAF ÷ RENAMU), por año del dato.
- **Meta:** las dos líneas suben; la de gasto corriente, hacia 100 %.
- **Origen:** SIAF + RENAMU (finanzas) + dimensión fecha.
- **Frecuencia:** anual, 2019–2025.
- **Visual:** líneas.
- **Lectura:** la autonomía cayó de **25,9 %** (2019) a **18,9 %** (2022), no porque bajaran los propios, sino porque el canon subió mucho; desde entonces se recupera hasta **25,2 %**. El gasto corriente cubierto se desplomó en 2020 (**44 %**, pandemia) y sube cada año desde 2021 hasta **58 %**.
- **Acción (hipótesis):** usar los años de canon alto para invertir en la capacidad de recaudar (catastro, rentas), no en gasto corriente.

**Métrica 6 · % del gasto corriente cubierto con ingresos propios, por clasificación A–G**
- **Qué muestra:** quién se sostiene y quién no, según el tipo de municipalidad.
- **Fórmula:** mediana, por clasificación A–G, de (ingresos propios ÷ gasto corriente declarado) de cada municipalidad.
- **Meta:** ≥ 100 %.
- **Origen:** SIAF + RENAMU + SISMEPRE (la clasificación A–G como dimensión).
- **Frecuencia:** anual (2024).
- **Visual:** columnas por A–G con una línea de referencia en 100 %.
- **Lectura:** solo Lima Metropolitana (C) se acerca a sostenerse (**88 %**). Las provinciales que no son ciudad principal (B, **13 %**) y los distritos rurales (G, **8 %**) dependen casi por completo de transferencias para operar.
- **Acción (hipótesis):** en B, E, F y G, la meta realista no es el 100 %, sino subir unos puntos cada año; priorizar ahí la asistencia técnica en recaudación.

**Métrica 7 · % de municipalidades con más autonomía que su clasificación, por departamento**
- **Qué muestra:** si las municipalidades de un departamento rinden mejor o peor que sus pares del mismo tipo, sin castigar a los departamentos con muchas municipalidades rurales.
- **Fórmula:** n.º de municipalidades del departamento cuya autonomía supera la mediana de su clasificación A–G ÷ n.º de municipalidades del departamento.
- **Meta:** ≥ 50 % (50 % = igual que sus pares).
- **Origen:** SIAF + SISMEPRE (la mediana del grupo A–G es parte del cálculo).
- **Frecuencia:** anual (2024).
- **Visual:** barras horizontales por departamento, ordenadas, con una línea en 50 %.
- **Lectura:** Callao (**86 %**), Madre de Dios (**82 %**) y Tacna (**75 %**) rinden más que sus pares; Loreto (**11 %**), Piura (**26 %**) y Tumbes (**31 %**), mucho menos.
- **Acción (hipótesis):** estudiar qué hacen las municipalidades de Tacna y Madre de Dios (rentas, cobranza) y llevarlo a Loreto y Piura.

**Métrica 8 · % del canon convertido en inversión**
- **Qué muestra:** si el canon, que por ley es para inversión, se convierte en obras.
- **Fórmula:** gasto de capital declarado ÷ canon y regalías recibidos.
- **Meta:** ≥ 100 % (al menos todo el canon se invierte).
- **Origen:** SIAF (canon, rubro 18) + RENAMU (gasto de capital) + dimensión fecha.
- **Frecuencia:** anual, 2019–2025.
- **Visual:** columnas por año con una línea de referencia en 100 %.
- **Lectura:** en **2023** bajó a **96 %**: se invirtió menos de lo que llegó por canon. En **2025** subió a **128 %**. Puede pasar de 100 % porque la inversión también se paga con otras fuentes.
- **Acción (hipótesis):** en los años por debajo de 100 %, revisar qué municipalidades acumulan canon sin ejecutar y apoyar su cartera de proyectos.

*Antes estaban en este dashboard:*
- *Brecha de autonomía con y sin personal de rentas* pasa al dashboard 3 (Capacidad): solo hay diferencia en el grupo E (10,9 % frente a 4,9 %), y en A y C todas tienen personal de rentas.
- *Canon por trabajador* se retira: no lleva a ninguna decisión.

## Dashboard 3 — Capacidad institucional

*¿Con qué personal y herramientas cuentan, y las más equipadas generan más?*

**Resumen del dashboard:** **8 métricas**, 4 en tarjetas (KPI) y 4 en gráficos.

| N.º | Métrica | Visual | Fuentes |
| --- | --- | --- | --- |
| 1 | Ingresos propios por trabajador | Tarjeta | SIAF + RENAMU |
| 2 | Personal por cada S/ 1 millón recaudado | Tarjeta | RENAMU + SIAF |
| 3 | % de municipalidades con personal exclusivo de rentas | Tarjeta | RENAMU |
| 4 | % de municipalidades con pago en línea | Tarjeta | RENAMU |
| 5 | Ingresos propios por trabajador, por clasificación A–G | Columnas por A–G | SIAF + RENAMU + SISMEPRE |
| 6 | Ingresos propios por trabajador con y sin personal de rentas, por clasificación A–G | Columnas agrupadas por A–G | SIAF + RENAMU + SISMEPRE |
| 7 | Ingresos propios por trabajador con y sin pago en línea, por tipo de municipalidad | Columnas agrupadas | SIAF + RENAMU |
| 8 | Predios por trabajador de rentas, por clasificación A–G | Columnas por A–G | SISMEPRE + RENAMU |

**Filtros (arriba, afectan a todo el dashboard):** año · departamento → provincia → distrito · tipo de municipalidad (provincial / distrital) · clasificación A–G.

**Definiciones que usa este dashboard:**
- **Personal total:** `P19D_T` del RENAMU (todas las modalidades de contrato).
- **Personal exclusivo de rentas:** `P32` (¿tiene?) y `P32_1_T` (cuántos).
- **Pago en línea:** `P31_3` (acepta el pago de tributos por internet).
- **Predios afectos:** n.º de predios afectos de la emisión inicial del predial (SISMEPRE, ESAT 3A).
- **Año:** el RENAMU de la edición *N* describe el año *N − 1*; el prototipo muestra 2024 (edición 2025). Las metas "≥ año anterior" funcionan en Power BI cuando el Silver del RENAMU tenga las ediciones 2020–2026.
- Las cifras de las métricas 1, 2, 5, 6, 7 y 8 son **medianas** de las municipalidades, para que Lima no arrastre el valor.

### Métricas en tarjetas (KPI)

**Métrica 1 · Ingresos propios por trabajador**
- **Fórmula:** mediana de (ingresos propios ÷ personal total) de cada municipalidad.
- **Meta:** ≥ año anterior.
- **Origen:** SIAF (ingresos propios, rubros 08 + 09) + RENAMU (personal), cruzados por `ubigeo` + año del dato.
- **Frecuencia:** anual.
- **Visual:** tarjeta.
- **Lectura:** la municipalidad típica genera **S/ 19 587** de ingresos propios al año por cada trabajador; es decir, lo que genera por sí misma no alcanza para pagar a ese trabajador.
- **Acción (hipótesis):** antes de contratar más personal, medir si la contratación sube los ingresos propios; priorizar puestos de rentas y fiscalización.

**Métrica 2 · Personal por cada S/ 1 millón recaudado**
- **Fórmula:** mediana de (personal total ÷ recaudado × 1 000 000) de cada municipalidad.
- **Meta:** ≤ la mediana de su clasificación A–G (no tener más personal que sus pares para el mismo dinero).
- **Origen:** RENAMU (personal) + SIAF (recaudado total).
- **Frecuencia:** anual.
- **Visual:** tarjeta.
- **Lectura:** la municipalidad típica tiene **3,4 trabajadores** por cada millón de soles que le entra.
- **Acción (hipótesis):** las que están muy por encima de su grupo deben revisar su planilla antes de pedir más transferencias.

**Métrica 3 · % de municipalidades con personal exclusivo de rentas**
- **Fórmula:** n.º de municipalidades con personal exclusivo de rentas ÷ n.º de municipalidades.
- **Meta:** ≥ año anterior (a largo plazo, 100 %: toda municipalidad necesita a alguien que cobre).
- **Origen:** RENAMU.
- **Frecuencia:** anual.
- **Visual:** tarjeta.
- **Lectura:** **67,2 %**: una de cada tres municipalidades no tiene a nadie dedicado solo a cobrar tributos. Casi todas las que faltan son distritales (en A y C todas tienen).
- **Acción (hipótesis):** en las distritales sin personal de rentas, empezar por un responsable compartido o un convenio con la provincial.

**Métrica 4 · % de municipalidades con pago en línea**
- **Fórmula:** n.º de municipalidades que aceptan el pago de tributos por internet ÷ n.º de municipalidades.
- **Meta:** ≥ año anterior.
- **Origen:** RENAMU.
- **Frecuencia:** anual.
- **Visual:** tarjeta.
- **Lectura:** **5,1 %**: casi ninguna municipalidad cobra por internet, salvo Lima Metropolitana (C, 76 %).
- **Acción (hipótesis):** empezar por las provinciales (A y D), que ya tienen personal de rentas y volumen de contribuyentes.

### Métricas en gráficos

**Métrica 5 · Ingresos propios por trabajador, por clasificación A–G**
- **Qué muestra:** cuánto genera cada trabajador según el tipo de municipalidad.
- **Fórmula:** mediana, por clasificación A–G, de (ingresos propios ÷ personal total).
- **Meta:** ≥ año anterior en cada grupo.
- **Origen:** SIAF + RENAMU + SISMEPRE (la clasificación A–G como dimensión).
- **Frecuencia:** anual (2024).
- **Visual:** columnas por A–G.
- **Lectura:** Lima Metropolitana (C) genera **S/ 103 mil** por trabajador; las provinciales de ciudad principal (A) y las otras ciudades principales (D), unos **S/ 34 mil**; los distritos rurales (G), **S/ 12,6 mil**.
- **Acción (hipótesis):** comparar cada municipalidad contra la mediana de su grupo, no contra Lima.

**Métrica 6 · Ingresos propios por trabajador con y sin personal de rentas, por clasificación A–G**
- **Qué muestra:** si tener personal de rentas va con más ingresos propios por trabajador, comparando dentro de cada grupo. Viene del dashboard 2, donde se medía con la autonomía.
- **Fórmula:** mediana de (ingresos propios ÷ personal total) de las municipalidades **con** personal exclusivo de rentas, frente a la de las que **no** tienen, por A–G. No se muestran los grupos de menos de 5 municipalidades.
- **Meta:** las que tienen personal de rentas, por encima de las que no.
- **Origen:** SIAF + RENAMU (`P32`) + SISMEPRE (la clasificación A–G como dimensión).
- **Frecuencia:** anual (2024).
- **Visual:** columnas agrupadas (con / sin) por A–G.
- **Lectura:** en total, las que tienen personal de rentas generan **S/ 22 399** por trabajador, frente a **S/ 12 523** las que no. Pero parte de esa diferencia es que las que no tienen son sobre todo distritos pequeños. Dentro de cada grupo, la ventaja se ve en E (**29 mil** frente a **19 mil**) y F (**20 mil** frente a **15 mil**); en B son iguales (**15,7 mil** frente a **16,1 mil**) y en G se invierte (**11 mil** frente a **16 mil**). En A, C y D no hay con quién comparar: todas o casi todas tienen (en D, solo 2 no tienen).
- **Acción (hipótesis):** priorizar la creación de oficinas de rentas en los grupos E y F, donde la diferencia es mayor.

**Métrica 7 · Ingresos propios por trabajador con y sin pago en línea, por tipo de municipalidad**
- **Qué muestra:** si cobrar por internet va con más ingresos propios.
- **Fórmula:** mediana de (ingresos propios ÷ personal total) de las municipalidades que aceptan pago en línea, frente a la de las que no, para provinciales y distritales.
- **Meta:** las que tienen pago en línea, por encima de las que no.
- **Origen:** SIAF + RENAMU (`P31_3` y personal).
- **Frecuencia:** anual (2024).
- **Visual:** columnas agrupadas (con / sin) por tipo.
- **Lectura:** provinciales: **S/ 64,6 mil** con pago en línea frente a **S/ 20,4 mil** sin él; distritales: **S/ 50,3 mil** frente a **S/ 18,6 mil**. Son pocas las que cobran en línea (10 provinciales y 85 distritales) y suelen ser las más urbanas: la diferencia muestra que van juntas, no que una cause la otra.
- **Acción (hipótesis):** probar el pago en línea en algunas provinciales de los grupos A y D y medir el cambio en el año siguiente.

**Métrica 8 · Predios por trabajador de rentas, por clasificación A–G**
- **Qué muestra:** la carga de trabajo de la oficina de rentas.
- **Fórmula:** mediana, por clasificación A–G, de (predios afectos emitidos ÷ personal exclusivo de rentas).
- **Meta:** ≤ la mediana nacional (**557** predios por trabajador); por encima, la oficina no alcanza a fiscalizar.
- **Origen:** SISMEPRE (ESAT 3A) + RENAMU (`P32_1_T`).
- **Frecuencia:** anual (2024).
- **Visual:** columnas por A–G con una línea de referencia en la mediana nacional.
- **Lectura:** en Lima Metropolitana (C) y las otras ciudades principales (D), cada trabajador de rentas atiende unos **710** predios; en los distritos rurales (G), **334**. Solo 597 municipalidades tienen los dos datos.
- **Acción (hipótesis):** en C, D y F, reforzar la oficina de rentas antes de actualizar el catastro, porque más predios sin más personal no se cobran.

*Antes estaban en este dashboard:*
- *Personal por cada S/ 1 millón recaudado* pasa de gráfico a tarjeta (métrica 2).
- *Efecto de la digitalización* sigue como métrica 7, con un nombre más claro.
- Entra la métrica 6, que viene del dashboard 2.

## Dashboard 4 — Gestión del impuesto predial

*¿Cuánto de lo que emiten cobran, cuánta deuda arrastran y ayuda tener personal de rentas o coactiva?*

Tarjetas de contexto: predial recaudado 2025 (SIAF), variación vs. 2024, municipalidades con ESAT 2024 (SISMEPRE).

| ID | Métrica | Fórmula | Fuentes | Visual | Lectura |
| --- | --- | --- | --- | --- | --- |
| 4.1 | **Tasa de cobranza** | Mediana de (predial recaudado, clasificador `1.2.1.1.1` + `1.2.1.1.2` ÷ emisión del año, ESAT 3A), por A–G | S ÷ M | Columnas por A–G (100 % de referencia) | Qué parte de lo que debía cobrar entró. Puede pasar de 100 % por cobro de deuda antigua |
| 4.2 | **Deuda en meses de cobranza** | Mediana de (saldo por cobrar al cierre, ESAT 3C ÷ predial recaudado × 12), por A–G | M ÷ S | Columnas por A–G | Cuántos meses de recaudación haría falta para cobrar toda la deuda |
| 4.3 | **Predial por trabajador de rentas** | Mediana de (predial recaudado ÷ `P32_1_T`), por A–G | S ÷ R | Columnas por A–G | Productividad del personal de rentas |
| 4.4 | **Efecto del área coactiva** | Mediana de la tasa de cobranza (4.1), con área coactiva (`P33A` = 1 o 2) vs. sin ella (`P33A` = 3), por A–G | S ÷ M × R | Columnas agrupadas | Si la vía coactiva acompaña una mejor cobranza |

> En Silver (`04_sismepre`) cada medida del ESAT se toma de su formulario por **abreviatura** (el número de formulario cambia entre años de aplicación) y del cierre del año.

## Dashboard 5 — Servicios a la ciudadanía

*¿Cuánto cobran por los servicios que prestan, y las que tienen más recursos prestan más?*

Tarjetas de contexto (RENAMU): % con serenazgo, efectivos de serenazgo, % con relleno sanitario, beneficiarios del Vaso de Leche.

| ID | Métrica | Fórmula | Fuentes | Visual | Lectura |
| --- | --- | --- | --- | --- | --- |
| 5.1 | **Arbitrio de serenazgo por sereno** | Mediana de (arbitrio de serenazgo recaudado ÷ efectivos de serenazgo `P69_1_T`), por A–G | S ÷ R | Columnas por A–G | Cuánto financia el vecino cada sereno |
| 5.2 | **Arbitrio de limpieza por tonelada** | Mediana de (arbitrio de limpieza pública ÷ (residuos recogidos `P41_1` kg/día × 365 ÷ 1 000)), por A–G | S ÷ R | Columnas por A–G | Cuánto se cobra por tonelada recogida |
| 5.3 | **Servicios según recursos** | % con serenazgo (`P69_1`), relleno sanitario (`P44_1`) y oficina ambiental (`P96`), por quintil de ingresos propios | R × S | Columnas agrupadas por quintil | ¿Las que más generan prestan más servicios? |
| 5.4 | **Cobro por licencia de edificación** | Mediana de (derecho de licencia de construcción recaudado ÷ licencias de edificación otorgadas, Σ `P35A_1…11`), por A–G | S ÷ R | Columnas por A–G | Cuánto ingresa por cada trámite de construcción |

El ESAT tiene formularios de arbitrios (4A–4E), pero sin montos en las columnas publicadas; por eso no hay tasa de cobranza de arbitrios.

## Dashboard 6 — Ficha por municipalidad

*¿Cómo está esta municipalidad en dinero, capacidad, predial y servicios, comparada con las de su mismo tipo?*

Se elige una municipalidad (departamento → municipalidad) y todo se compara con la **mediana de su grupo** (misma clasificación A–G del SISMEPRE, o "sin clasificación").

| ID | Métrica | Fórmula | Fuentes | Visual | Lectura |
| --- | --- | --- | --- | --- | --- |
| 6.1 | **Tarjetas frente al grupo** | Recaudado por trabajador (dashboard 1, métrica 6), ingresos propios por trabajador (dashboard 3, métrica 1), gasto corriente cubierto con ingresos propios (dashboard 2, métrica 3), tasa de cobranza (4.1) y deuda en meses (4.2): valor de la municipalidad y mediana del grupo | S, R, M | Tarjetas con "Grupo: …" | Si está por encima o por debajo de sus pares |
| 6.2 | **Posición en su grupo** | Percentil en ingresos propios por trabajador, cobertura del gasto, tasa de cobranza, predial por trabajador de rentas, arbitrio por sereno y arbitrio por tonelada | S, R, M | Barras de 0 a 100 (50 = mediana) | En qué está bien y en qué atrasada |
| 6.3 | **Cuánto cubre con su dinero** | Cobertura del gasto (recaudado ÷ gasto), gasto corriente cubierto con lo propio y tasa de cobranza: municipalidad vs. mediana del grupo | S ÷ R, S ÷ M | Columnas agrupadas | Su margen frente a sus pares |
| 6.4 | **Servicios: cuánto cobra por unidad** | Arbitrio por sereno, por tonelada, por licencia de edificación y predios por trabajador de rentas: municipalidad vs. mediana del grupo | S ÷ R, M ÷ R | Tabla | Qué servicios financia mejor o peor que sus pares |

En Power BI: un *slicer* de municipalidad, y medidas DAX que calculan la mediana y el percentil dentro del grupo A–G de la municipalidad elegida.

## Anexo — Calidad de datos

No es uno de los 6 dashboards de decisión: muestra el control de calidad del pipeline (requisito 4). Las dos últimas también combinan fuentes.

*¿Qué tan confiables y al día están los datos? ¿Qué se excluyó y por qué? ¿Cuánto se puede cruzar?*

| ID | Métrica | Fórmula | Fuente | Visual | Lectura |
| --- | --- | --- | --- | --- | --- |
| A.1 | Recorrido de las filas | Bronze → fuera de alcance / cuarentena → Silver → Gold | `volumenes.parquet` | Embudo | Que no se pierda nada sin explicación |
| A.2 | Reglas por estado | N.º de reglas en OK, ALERTA, CUARENTENA y DETENIDO | Bitácoras | Matriz regla × ejecución | Salud del pipeline |
| A.3 | Filas con alerta | Filas con `_alertas` por regla | Hechos de Gold | Barras con detalle | Qué revisar |
| A.4 | Frescura | Última descarga y última carga por fuente | Manifest y bitácoras | Tarjetas (en rojo si es antigua) | Si los datos están al día |
| A.5 | **Cobertura entre fuentes** | % de municipalidades del SIAF que también están en el RENAMU, en la clasificación A–G y en el ESAT | S × R × M | Barras | Hasta dónde se puede cruzar cada métrica |
| A.6 | **Control RENAMU vs. SIAF** | Ingreso total declarado (RENAMU) vs. recaudado (SIAF), por año | R vs. S | Líneas + diferencia | Consistencia entre fuentes (2019–2024: ±0,2 %; 2025: +2,9 %, edición reciente) |

---

## Resumen: qué fuentes usa cada métrica

El agrupamiento por clasificación A–G es un eje de comparación, no cuenta como fuente de la fórmula (salvo en la métrica 7 del dashboard 2, en 6.x y en A.5, donde la mediana del grupo es parte del cálculo).

| Dashboard | Métricas | SIAF | RENAMU | SISMEPRE |
| --- | --- | --- | --- | --- |
| 1 Panorama | Métricas 1–8 (4 tarjetas + 4 gráficos) | 8 | 4 | 2 |
| 2 Autonomía | Métricas 1–8 (4 tarjetas + 4 gráficos) | 8 | 4 | 2 |
| 3 Capacidad | Métricas 1–8 (4 tarjetas + 4 gráficos) | 5 | 8 | 3 |
| 4 Predial | 4.1–4.4 | 4 | 2 | 3 |
| 5 Servicios | 5.1–5.4 | 4 | 4 | — |
| 6 Ficha | 6.1–6.4 | 4 | 4 | 4 |

En el dashboard 1 (ya revisado en formato KPI), cada tarjeta y cada gráfico es una métrica: 8 en total; la tabla dice en cuántas entra cada fuente. Todos los gráficos combinan al menos dos fuentes; de las tarjetas, solo la cobertura del gasto cruza fuentes, y las otras tres son del SIAF (la ejecución compara lo real con la meta, como en el parcial). Lo mismo en los dashboards 2 y 3. Los dashboards 4 a 6 cuentan solo sus 4 gráficos y están pendientes de revisión en el mismo formato.

## Qué implica para Silver y Gold (después de acordar esto)

| Capa | Cambio |
| --- | --- |
| Silver RENAMU | Rehacer `05a`/`05b` para las **ediciones 2020–2026** con: personal (`P19D_T`, `P32`, `P32_1_T`), pago en línea (`P31_3`), área coactiva (`P33A`), licencias de edificación (`P35A_*`), serenazgo (`P69_1`, `P69_1_T`), residuos (`P41_1`, `P44_1`), oficina ambiental (`P96`), Vaso de Leche y finanzas (ingresos y gastos por categoría) |
| Silver SISMEPRE | Construir `04_sismepre`: clasificación A–G y ESAT por abreviatura de formulario (3A emisión y predios, 3B recaudación ordinaria y coactiva, 3C saldos) |
| Silver SIAF | Sin cambios: los arbitrios (limpieza, serenazgo) y la licencia de construcción ya están en `especifica_det_nombre` |
| Gold | Ajustar el boceto de `data/gold/gold.md`: un hecho por municipalidad × año con las tres fuentes, para que cada métrica sea una medida DAX de cociente |

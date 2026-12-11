# ¿Pueden las municipalidades del Perú sostenerse con lo que recaudan?

**Solo el 30,5 % de su ingreso lo generan ellas mismas (2025).** El resto son transferencias y otros recursos.

*Ingresos municipales 2020–2026 · Business Intelligence · Examen final*

**Contenido:** [1. Análisis del caso](#1-análisis-del-caso) · [2. Solución técnica](#2-solución-técnica) · [3. Dashboards](#3-dashboards) · [4. Lecciones aprendidas](#4-lecciones-aprendidas)

---

# 1. Análisis del caso

## De cada S/ 100 que reciben, solo S/ 30 los generan ellas

En 2025, **1 892 municipalidades** recibieron **S/ 31 598 millones**.

![Autonomía fiscal por clasificación del MEF, 2025](img/autonomia.png)

*Autonomía fiscal: % del ingreso que es propio, por clasificación del MEF, 2025.*

- **81 %** es propio en Lima Metropolitana (C).
- **4 %** es propio en los distritos rurales (G), donde el 59 % es canon.

---

## Seis preguntas se convirtieron en 45 KPIs

| | Pregunta | KPIs principales |
| --- | --- | --- |
| 1 | ¿Dependen de otros? | Autonomía fiscal, dependencia del canon |
| 2 | ¿Cobran sus impuestos? | Predial por trabajador, prácticas tributarias |
| 3 | ¿Conocen sus predios? | Cobertura de fiscalización, catastro |
| 4 | ¿Cobran lo que emiten? | Cobranza del año, deuda en meses |
| 5 | ¿Cobran por sus servicios? | Arbitrios, servicios según autonomía |
| 6 | ¿Tienen herramientas? | Canales digitales, sistema del MEF |

**6 preguntas → 45 KPIs (+10 de auditoría) → qué datos hacen falta → Bronze, Silver y Gold**

---

## Una fuente dice cuánto; cruzarlas dice por qué

| Fuente | Entidad | Qué aporta |
| --- | --- | --- |
| **SIAF** | MEF | Cuánto recauda cada municipalidad, por mes y tipo de ingreso |
| **RENAMU** | INEI | Con qué cuenta: personal, servicios y canales digitales |
| **SISMEPRE** | MEF | Cómo cobra el predial: emisión, cobranza, deuda y prácticas |
| **Clasificación A–G** | MEF | Con quién se compara: siempre municipalidades de su mismo tipo |

> **Ejemplo:** predial recaudado (SIAF) ÷ personal de rentas (RENAMU) = **S/ 57 907 de predial por trabajador** (mediana)

---

# 2. Solución técnica

## Arquitectura Medallion: cada capa tiene una sola tarea

```mermaid
flowchart LR
    F["<b>Fuentes</b><br/>MEF e INEI<br/>CSV, ZIP y PDF"] --> B["<b>Bronze</b><br/>Dato crudo, sin tocar<br/>7,3 GB"]
    B --> S["<b>Silver</b><br/>a) Analizar y mapear<br/>b) Tipar y limpiar"]
    S --> G["<b>Gold</b><br/>4 dimensiones, 5 hechos<br/>55 KPIs"]
    G --> D["<b>Streamlit</b><br/>6 dashboards<br/>2 de auditoría"]
```

**Auditoría:** cada notebook deja su bitácora, y con eso se sabe qué pasó con cada fila.

| Herramienta | Para qué |
| --- | --- |
| PySpark + Jupyter | Procesan los datos |
| Parquet | Guarda Silver y Gold |
| `kpis.yaml` | Una sola definición de cada KPI |
| Streamlit | Muestra los dashboards; solo lee Gold |

---

## Llegan 17,9 millones de filas; 5 millones entran al análisis

![Destino de las filas que llegan a Bronze](img/filas.png)

| Fuente | Llegan (Bronze) | Quedan fuera | Entran al análisis | Filas en Gold |
| --- | ---: | ---: | ---: | ---: |
| SIAF | 15 204 055 | 10 618 254 | 4 585 801 | 156 238 |
| RENAMU | 2 240 471 | 2 229 158 | 11 313 | 11 313 |
| SISMEPRE | 493 843 | 132 761 | 361 082 | 9 158 |
| Clasificación del MEF | 1 891 | 0 | 1 891 | en dimensiones |
| **Total** | **17 940 260** | **12 980 173** | **4 960 087** | **189 930** ¹ |

**Qué se obvió:**
- **10,4 M fuera de período:** años anteriores a 2020.
- **2,5 M fuera de alcance:** gobierno nacional y regional, centros poblados y texto libre del cuestionario (por privacidad).
- **0,06 M por depuración:** versiones repetidas y formularios vacíos.

¹ *Incluye 13 221 filas de la tabla central municipalidad × año.*

---

## El corte es 2020–2026, con 2025 como año principal

| Fuente | 2020 | 2021 | 2022 | 2023 | 2024 | **2025** | 2026 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| SIAF (por mes) | Sí | Sí | Sí | Sí | Sí | **Sí** | Parcial |
| RENAMU (anual) | Sí | Sí | Sí | Sí | Sí | **Sí** | — |
| SISMEPRE: cobranza | Sí | Sí | Sí | Sí | Sí | **Sí** | Parcial |
| SISMEPRE: cuestionario | — | — | Sí | Sí | Sí | **Sí** | Parcial |

- **2009–2019:** se descargó, pero no entra al análisis.
- **2025:** último año completo, base de los dashboards.
- **2026:** parcial; SIAF hasta noviembre, sin RENAMU.

---

## Ninguna fila queda fuera sin un motivo registrado

| Qué encontramos | Qué hicimos |
| --- | --- |
| Versiones repetidas y formularios vacíos (SISMEPRE) | Nos quedamos con la válida |
| 74 filas copiadas en el SIAF | Se unieron en 37; el monto no cambia |
| Códigos distintos cada año (RENAMU) | Un mapeo por edición |
| 9 filas dañadas | Cuarentena, con su motivo |
| 137 registros atípicos (2025) | 29 salen solo del KPI que distorsionan |

**69 reglas** con severidad y acción. Última corrida, 60 controles: **47 bien · 12 alertas · 1 cuarentena**.

---

## Gold: una estrella de 4 dimensiones y 5 tablas de hechos

![Estrella de Gold y tablas de KPIs](img/modelo_gold.png)

- Las 5 tablas de hechos comparten **municipalidad, año y perfil**; el SIAF usa además el **mes**.
- Los **KPIs** se guardan ya calculados por año y grupo.
- La **auditoría** es un modelo aparte, porque describe corridas y no municipalidades.

<details><summary>Ver la estrella con todos sus campos</summary>

![Modelo estrella completo](img/modelo_estrella.png)

</details>

<details><summary>Ver el modelo de KPIs</summary>

![Modelo de KPIs](img/modelo_kpis.png)

</details>

<details><summary>Ver el modelo de auditoría</summary>

![Modelo de auditoría](img/modelo_auditoria.png)

</details>

---

> **En vivo:** Auditoría B (recorrido de los datos) y Auditoría A (calidad).

<details><summary>Ver captura: Auditoría B</summary>

![Auditoría B](img/auditoria_b.png)

</details>

<details><summary>Ver captura: Auditoría A</summary>

![Auditoría A](img/auditoria_a.png)

</details>

---

# 3. Dashboards

Se muestran **en vivo**. El hilo es el dinero de una municipalidad. Cifras de 2025.

| | Pregunta | Qué encontramos |
| --- | --- | --- |
| 1 · Panorama financiero | ¿Dependen de otros? | Sí: solo el **30,5 %** de su ingreso es propio |
| 2 · Gestión tributaria | ¿Cobran sus impuestos? | Solo el **16 %** aplica 4 o más prácticas, y son las más autónomas |
| 3 · Catastro | ¿Conocen sus predios? | Poco: se fiscaliza el **4,5 %** al año |
| 4 · Cobranza | ¿Cobran lo que emiten? | Mejora: **73 %**, frente a 51 % en 2020 |
| 5 · Servicios | ¿Cobran por sus servicios? | Pocas: por limpieza, el **34 %** de las que recogen basura |
| 6 · Digitalización | ¿Tienen herramientas? | El **62 %** tiene un canal digital, pero solo el 3,5 % cobra por su web |

<details><summary>Ver captura: 1 · Panorama financiero</summary>

![Panorama financiero](img/d1_panorama.png)

</details>

<details><summary>Ver captura: 2 · Gestión tributaria</summary>

![Gestión tributaria](img/d2_tributaria.png)

</details>

<details><summary>Ver captura: 3 · Catastro y fiscalización</summary>

![Catastro y fiscalización](img/d3_catastro.png)

</details>

<details><summary>Ver captura: 4 · Cobranza y morosidad</summary>

![Cobranza y morosidad](img/d4_cobranza.png)

</details>

<details><summary>Ver captura: 5 · Servicios y arbitrios</summary>

![Servicios y arbitrios](img/d5_servicios.png)

</details>

<details><summary>Ver captura: 6 · Digitalización y gestión</summary>

![Digitalización y gestión](img/d6_digital.png)

</details>

---

## Conclusión: la gestión también cuenta, no solo la riqueza

| | Hallazgo | Recomendación |
| --- | --- | --- |
| **34 % vs. 7 %** | Las que aplican 4–6 buenas prácticas son mucho más autónomas que las de 0–1 | Priorizar asistencia técnica a las de 0–1 prácticas |
| **76 % y 3 %** | Tienen área de catastro, pero casi ninguna un plan catastral | Pasar del área al plan: metas de catastro por clase |
| **18 %** | Usa el sistema de recaudación gratuito del MEF | Difundirlo primero en los distritos F y G |
| **34 % y 1 233** | Solo 34 % cobra la limpieza; 1 233 no cobran ningún arbitrio | Aprobar o actualizar la ordenanza de arbitrios, empezando por limpieza |

---

# 4. Lecciones aprendidas

## Construimos antes de decidir qué medir, y hubo que rehacer

| 20 nov | 22 nov | 27 nov | 4 dic | 9 dic | 11 dic |
| --- | --- | --- | --- | --- | --- |
| Bronze: descarga de las fuentes | Silver del RENAMU, solo con finanzas | Primeras métricas | KPIs aprobados: piden personal y servicios | Silver rehecho y Gold | Dashboards listos |

**17 días** entre el primer Silver y el que de verdad servía.

- Limpiamos lo que había, no lo que hacía falta.
- Saltábamos de una fuente a otra sin terminar ninguna.

---

## Cuatro lecciones que nos llevamos

| | Qué nos pasó | Qué haríamos ahora |
| --- | --- | --- |
| 1 | Limpiamos datos antes de definir las métricas | Primero los KPIs; después, solo los datos que piden |
| 2 | Avanzábamos varias fuentes a la vez, a medias | Cerrar una fuente antes de abrir la siguiente |
| 3 | Los códigos y formatos cambian cada año | Silver en dos pasos: a) analizar y mapear, b) tipar y limpiar |
| 4 | Corríamos todo a mano y vimos tarde los errores | Automatizar con Airflow y validar atípicos desde el inicio |

Hoy un solo comando corre todo en 10 minutos. Airflow sumaría horario, reintentos y avisos.

---

## No nos faltó herramienta, nos faltó orden

Si empezáramos de nuevo: **preguntas y KPIs → analizar cada fuente → tipar y limpiar → Gold y dashboards → automatizar (Airflow)**

**Gracias. ¿Preguntas?**

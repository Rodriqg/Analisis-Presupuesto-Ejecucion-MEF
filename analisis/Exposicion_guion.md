# Guion de la exposición · Examen final (unos 38 minutos)

La presentación es [`Exposicion.pptx`](Exposicion.pptx): 12 láminas y 8 de respaldo, con lo que hay que decir en las notas de cada una. Los dashboards se muestran en vivo en Streamlit. Este archivo es para ensayar: no se proyecta.

| Bloque | Min | Con qué | Quién |
| --- | --- | --- | --- |
| 1. Análisis del caso | 5 | Láminas 1 a 4 | Los 2 que construyeron el proyecto |
| 2. Solución técnica | 9 | Láminas 5 a 8 y, en vivo, **Auditoría B** y **Auditoría A** | Los 2 que construyeron el proyecto |
| 3. Dashboards | 18 | Streamlit (1 a 6) y, al final, lámina 9 | Uno por persona, 3 min |
| 4. Lecciones aprendidas | 6 | Láminas 10 a 12 | Los 2 que construyeron el proyecto |

Las cifras son de 2025, el último año completo, y salen de `fact_kpi` (Gold).

---

## 1. Análisis del caso (5 min)

| Lámina | Qué decir |
| --- | --- |
| 1 · Portada | "¿Pueden las municipalidades del Perú sostenerse con lo que recaudan? Solo el 30,5 % de su ingreso lo generan ellas." |
| 2 · El problema | "En 2025 recibieron S/ 31 598 millones. Lima Metropolitana (C) se financia en 81 % con recursos propios; los distritos rurales (G), en 4 %, y ahí el 59 % del ingreso es canon." |
| 3 · Preguntas y KPIs | "Cada pregunta es un dashboard. De ahí salen 45 KPIs, más 10 de auditoría, y ellos dicen qué datos hacen falta." |
| 4 · Las fuentes | "El SIAF dice cuánto recauda. Al cruzarlo con el personal (RENAMU) y las prácticas (SISMEPRE) aparece el porqué. La llave es el ubigeo más el año." |

---

## 2. Solución técnica (9 min)

| Lo que pidió el profesor | Dónde se responde |
| --- | --- |
| Cómo construyeron su arquitectura | Lámina 5 |
| Cuántos datos llegan (stage) y con cuántos se quedan | Lámina 6. El "stage" es nuestro Bronze: el dato crudo |
| Qué componentes se obviaron en Bronze | Lámina 6 y **Auditoría B** |
| Corte de temporalidad | Lámina 7 |
| Depuración y calidad de datos | Lámina 8, **Auditoría B** y **Auditoría A** |

| Lámina | Qué decir |
| --- | --- |
| 5 · Arquitectura | "Cada capa tiene una sola tarea. Bronze guarda sin tocar, Silver analiza y limpia, Gold arma la estrella y los KPIs. Cada notebook deja su bitácora." |
| 6 · Volumen | "Llegan 17,9 millones de filas. El 58 % es anterior a 2020 y el 14 % no es de municipalidades. Entran 5 millones, que se suman en 189 930 filas de Gold." |
| 7 · Tiempo | "Analizamos 2020–2026. El año principal es 2025, el último completo; 2026 es parcial." |
| 8 · Calidad | "69 reglas revisan los datos. En la última corrida: 47 controles bien, 12 alertas y 1 cuarentena." Aquí se pasa a Streamlit |

**En vivo:**
- **Auditoría B (2 min):** gráfico 1 (a dónde va cada fila) y el panel "¿Qué quedó fuera o se marcó, y por qué?". *"Nada queda fuera sin motivo. Solo 9 filas en cuarentena: comillas mal cerradas en texto libre; ninguna afecta un KPI."*
- **Auditoría A (2 min):** concordancia y registros a revisar. *"El predial del ESAT y el del SIAF coinciden en 99,8 %. En 2025 hay 137 registros a revisar: 108 se quedan porque son posibles y 29 salen solo del KPI que distorsionan."*

**Si preguntan:**
- **¿Perdieron datos, de 17,9 millones a 190 mil?** No. Una parte no era del estudio y el resto se sumó: miles de ingresos de una municipalidad en un mes pasan a una fila. El dinero cuadra entre capas.
- **¿69 reglas o 60 controles?** Son 69 reglas: 52 del catálogo y 17 del perfilado de Bronze. Los 60 son los resultados de la última corrida de cada notebook.
- **¿Atípico y alerta es lo mismo?** No. La alerta entra marcada para revisar. El atípico es imposible o muy improbable y sale solo del KPI que distorsiona.
- **¿Cómo saben que las cifras están bien?** Recalculamos 1 919 valores por otro camino, sin el motor de KPIs, y coinciden con Gold.

---

## 3. Dashboards (18 min)

**Hilo:** seguimos el dinero de una municipalidad. Cada uno sigue este orden en 3 minutos: **pregunta → cifra principal → qué sorprende → qué recomienda**. La pista es un punto de partida: busca en tu dashboard algo más, por ejemplo filtrando tu departamento o tu distrito.

### 1 · Panorama financiero
- **Pregunta:** ¿las municipalidades dependen de otros?
- **Cifra principal:** solo 30,5 % del ingreso es propio.
- **Qué sorprende:** en los distritos rurales (G) es 4,3 % y el canon pesa 59 %.
- **Pista:** ¿qué pasaría en G si baja el canon?
- **Frase para pasar al 2:** "Si dependen tanto, ¿cobran bien sus impuestos?"

### 2 · Gestión tributaria
- **Pregunta:** ¿cobran bien el predial?
- **Cifra principal:** S/ 3 148 millones de predial; S/ 57 907 por trabajador de rentas (mediana).
- **Qué sorprende:** con 4–6 buenas prácticas la autonomía mediana es 34 %; con 0–1, 7 %. Es una asociación, no prueba causa.
- **Pista:** ¿por qué el predial pesa más en D que en C?
- **Frase para pasar al 3:** "Para cobrar el predial hay que saber qué predios existen."

### 3 · Catastro y fiscalización
- **Pregunta:** ¿conocen sus predios?
- **Cifra principal:** se fiscaliza 4,5 % de los predios al año; revisarlos todos tomaría unos 22 años.
- **Qué sorprende:** 76 % tiene área de catastro, pero solo 3 % tiene un plan catastral.
- **Pista:** ¿tener más personal de rentas ayuda a fiscalizar?
- **Frase para pasar al 4:** "Conocer el predio no basta: hay que cobrarlo."

### 4 · Cobranza y morosidad
- **Pregunta:** ¿cobran lo que emiten?
- **Cifra principal:** se cobra 73 % de lo emitido; era 51 % en 2020.
- **Qué sorprende:** la deuda bajó de 9,9 a 4,9 meses de predial (mediana).
- **Pista:** en B y D recuperan más deuda las que **no** tienen área coactiva. ¿Por qué podría ser?
- **Frase para pasar al 5:** "Eso es el predial. ¿Y los servicios?"

### 5 · Servicios y arbitrios
- **Pregunta:** ¿cobran por los servicios que prestan?
- **Cifra principal:** S/ 2 011 millones en arbitrios: limpieza, serenazgo, y parques y jardines.
- **Qué sorprende:** el 91 % cuida áreas verdes, pero solo el 21 % cobra por ello.
- **Pista:** la brecha de serenazgo entre Q1 y Q5 creció de 31 a 39 puntos en un año.
- **Frase para pasar al 6:** "¿Tienen al menos herramientas para cobrar mejor?"

### 6 · Digitalización y gestión
- **Pregunta:** ¿tienen herramientas?
- **Cifra principal:** 62 % tiene al menos un canal digital.
- **Qué sorprende:** casi todo es mesa de partes virtual; solo 3,5 % permite pagar por web.
- **Pista:** solo 18 % usa el sistema de recaudación gratuito del MEF. ¿Quiénes son?

### Conclusión (lámina 9)
"La gestión también cuenta, no solo la riqueza. Ahí puede intervenir el MEF: asistencia técnica a quienes tienen 0–1 prácticas, planes catastrales y difusión del sistema gratuito." Decir que son asociaciones, no causas.

---

## 4. Lecciones aprendidas (6 min)

**Lámina 10 · Qué nos pasó.** "La indicación era empezar por las métricas y lo hicimos al revés. El 22 de noviembre cerramos Silver del RENAMU solo con finanzas. Los KPIs pidieron personal, servicios y canales digitales: hubo que rehacerlo, y recién cerró el 9 de diciembre, 17 días después."

**Lámina 11 · Las cuatro lecciones**

| # | Qué nos pasó | Qué haríamos ahora |
| --- | --- | --- |
| 1 | Limpiamos datos antes de definir las métricas | Primero los KPIs; después, solo los datos que piden |
| 2 | Avanzábamos varias fuentes a la vez, a medias | Cerrar una fuente antes de abrir la siguiente |
| 3 | Los códigos y formatos cambian cada año | Silver en dos pasos por fuente: **a** (analizar y mapear) y **b** (tipar y limpiar) |
| 4 | Corríamos todo a mano y vimos tarde los errores | Automatizar con Airflow y validar atípicos desde el inicio. Ejemplo: una emisión errónea de S/ 245 M en Jayanca bajaba la cobranza de la clase F a 7 %; la real es 46 % |

**Cuidado con Airflow:** no habría evitado rehacer el RENAMU, porque eso fue planificación. Decir: "Nos habría ahorrado correr los notebooks a mano cada vez. Hoy lo hace un solo comando, en 10 minutos; el siguiente paso es programarlo, con reintentos y avisos."

**Lámina 12 · Cierre.** "No nos faltó herramienta, nos faltó orden: primero qué medir, luego qué datos, y recién ahí construir."

---

## Antes de exponer
- [ ] Usar **una sola PC** con los datos ya cargados: el SIAF se actualiza a diario y otra corrida puede cambiar las cifras de 2026.
- [ ] Levantar la app: `cd consumo/streamlit && ../../.venv/bin/streamlit run app.py`, con el año 2025.
- [ ] Abrir dos pestañas del navegador: <http://localhost:8501> (dashboard 1) y <http://localhost:8501/db_pipeline> (Auditoría B; de ahí se pasa a la A con el menú).
- [ ] Agregar los nombres del equipo en la lámina 1.
- [ ] Ensayar con cronómetro: 3 minutos por dashboard.
- [ ] Si falla la demo, usar las láminas de respaldo (13 a 20).

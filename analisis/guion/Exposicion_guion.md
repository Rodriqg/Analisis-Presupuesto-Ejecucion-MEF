# Guion lámina por lámina · unos 40 minutos

Sirve igual para [`Exposicion.pptx`](../Exposicion.pptx) y [`Exposicion.md`](../Exposicion.md): **cada lámina tiene el mismo título que su subsección del `.md`**, en el mismo orden. Es para ensayar; no se proyecta. Cifras de 2025, salvo que se indique otro año.

| Láminas | Tema | Min | Quién |
| --- | --- | ---: | --- |
| 1–4 | Análisis del caso | 5 | Los 2 que construyeron el proyecto |
| 5–10 | Solución técnica (la 10 es en vivo) | 11 | Los 2 que construyeron el proyecto |
| — | [Dashboards en vivo](#dashboards-en-vivo) | 18 | Uno por persona, 3 min |
| 11 | Conclusión | 1,5 | Los 2 que construyeron el proyecto |
| 12–14 | Lecciones aprendidas | 5 | Los 2 que construyeron el proyecto |

---

# 1. Análisis del caso

## Lámina 1 · ¿Pueden las municipalidades del Perú sostenerse con lo que recaudan? (30 s)

**Señala:** el 30,5 %.

> "Buenas. Nuestra pregunta es simple: ¿pueden las municipalidades sostenerse con lo que recaudan? La mayoría, no. De todo lo que reciben, solo el 30,5 % lo generan ellas."

**Pasa a la 2:** "Veamos quiénes pueden y quiénes no."

## Lámina 2 · De cada S/ 100 que reciben, solo S/ 30 los generan ellas (1 min 15 s)

**Señala:** la barra C y luego la G.

> "En 2025 recibieron 31 598 millones de soles. Pero miren la diferencia: en Lima Metropolitana, 81 de cada 100 soles son propios. En los distritos rurales, 4. Y ahí el 59 % es canon, un dinero que sube y baja con el precio de los minerales y que ellos no controlan."

**Si preguntan:**
- **¿Qué es ingreso propio?** Impuestos municipales y recursos directamente recaudados, como arbitrios y tasas. No cuenta saldos de años anteriores.
- **¿Qué son las letras?** La clasificación del MEF: A, provinciales de ciudad principal; B, las demás provinciales; C, Lima Metropolitana; D, otras ciudades principales; E, F y G, distritos, del más urbano al más rural.

**Pasa a la 3:** "Para entender por qué, dividimos el problema en seis preguntas."

## Lámina 3 · Seis preguntas se convirtieron en 45 KPIs (1 min 15 s)

**Señala:** las preguntas, de la 1 a la 6; al final, la franja de abajo.

> "Seguimos el dinero: ¿dependen de otros?, ¿cobran sus impuestos?, ¿conocen sus predios?, ¿cobran lo que emiten?, ¿cobran por sus servicios? y ¿tienen herramientas? Cada pregunta es un dashboard. De ahí salen 45 KPIs, y ellos dicen qué datos necesitamos."

**Si preguntan:**
- **¿Son 45 o 55?** 45 de negocio y 10 de auditoría, que miden la calidad de los datos.

**Pasa a la 4:** "¿De dónde salen esos datos?"

## Lámina 4 · Una fuente dice cuánto; cruzarlas dice por qué (2 min)

**Señala:** la tabla y después el ejemplo de abajo.

> "Usamos cuatro fuentes públicas. El SIAF dice cuánto dinero entra. El RENAMU, con qué cuenta cada municipalidad. El SISMEPRE, cómo cobra el predial. Y la clasificación del MEF permite comparar solo entre similares. Lo valioso es cruzarlas: si dividimos el predial del SIAF entre el personal de rentas del RENAMU, la municipalidad típica recauda 57 907 soles por trabajador. Ninguna fuente sola lo dice."

**Si preguntan:**
- **¿Cómo las cruzaron?** Por ubigeo y año.
- **¿Todas están en las cuatro?** No. El SISMEPRE solo cubre a las que tienen meta del predial: la mitad está en SIAF, RENAMU y SISMEPRE a la vez.
- **¿El cruce prueba la causa?** No. Muestra asociaciones; dice dónde mirar.

**Pasa a la 5:** "Ahora, cómo lo construimos."

---

# 2. Solución técnica

## Lámina 5 · Arquitectura Medallion: cada capa tiene una sola tarea (2 min)

**Señala:** las cajas, de izquierda a derecha, y la franja de auditoría.

> "Cada capa tiene una sola tarea. Bronze guarda el dato tal como llega. Silver trabaja en dos pasos: primero analiza y mapea, luego tipa y limpia. Gold arma el modelo estrella y calcula los KPIs. Streamlit solo lee Gold. Y cada notebook deja su bitácora: por eso sabemos qué pasó con cada fila."

**Si preguntan:**
- **¿Por qué PySpark?** Por el volumen: casi 18 millones de filas y 7,3 GB.
- **¿Por qué un solo archivo de KPIs?** Para que Gold y los dashboards usen la misma fórmula y den la misma cifra.
- **¿Por qué Streamlit y no Power BI?** Está en Python, como el resto del proyecto, y reutiliza esas fórmulas.

**Pasa a la 6:** "¿Cuántos datos pasan por ahí?"

## Lámina 6 · Llegan 17,9 millones de filas; 5 millones entran al análisis (2 min)

**Señala:** la barra, por tramos; después, la fila Total.

> "A Bronze llegan 17,9 millones de filas. 10,4 millones son de años anteriores a 2020. 2,5 millones están fuera de alcance, sobre todo porque son del gobierno nacional o regional. Quedan 5 millones, que al sumarse se vuelven 189 930 filas en Gold."

**Si preguntan:**
- **¿Cuál es el stage?** Bronze: el dato crudo.
- **¿Perdieron datos?** No. Parte no era del estudio y el resto se sumó: los ingresos de una municipalidad en un mes pasan a una fila. El dinero cuadra entre capas.
- **¿Por qué el RENAMU baja tanto?** Casi todo es de años anteriores a 2020: 2,2 de sus 2,24 millones de filas.

**Pasa a la 7:** "¿Y por qué desde 2020?"

## Lámina 7 · El corte es 2020–2026, con 2025 como año principal (1 min)

**Señala:** la columna 2025 y los huecos.

> "Analizamos de 2020 a 2026. El año principal es 2025, el último completo. 2026 es parcial: el SIAF llega a noviembre y todavía no hay RENAMU. Y el cuestionario del SISMEPRE recién empieza en 2022."

**Si preguntan:**
- **¿Por qué no usan 2026?** Compararlo con un año completo engaña. Donde se muestra, se compara con los mismos meses de 2025.

**Pasa a la 8:** "¿Y podemos confiar en esos datos?"

## Lámina 8 · Ninguna fila queda fuera sin un motivo registrado (1 min 30 s)

**Señala:** la tabla, dos ejemplos nada más; luego el gráfico de controles.

> "Tenemos 69 reglas. En la última corrida, 47 controles salieron bien, 12 con alerta y 1 con cuarentena. Dos ejemplos: 74 filas copiadas del SIAF se unieron en 37, sin cambiar el monto. Y de 137 registros atípicos, solo 29 se excluyen, y únicamente del KPI que distorsionan."

**Si preguntan:**
- **¿69 reglas o 60 controles?** 69 son las reglas definidas; 60, los resultados de la última corrida.
- **¿Alerta, cuarentena y atípico es lo mismo?** No. La alerta entra marcada. La cuarentena se aparta. El atípico se lista para revisarlo, y si es imposible sale solo del KPI que distorsiona.
- **¿Por qué no borran los atípicos?** Porque 108 de los 137 son posibles.
- **¿Cómo saben que las cifras están bien?** Recalculamos 1 919 valores por otro camino y coinciden con Gold.

**Pasa a la 9:** "Ya limpios, así quedan organizados."

## Lámina 9 · Gold: una estrella de 4 dimensiones y 5 tablas de hechos (1 min 30 s)

**Señala:** el centro, luego las cajas celestes y al final el panel de KPIs.

> "Esto es Gold. En el centro están los hechos: cinco tablas, una central y cuatro con los datos de cada fuente. Alrededor, las dimensiones con las que filtramos: municipalidad, año, mes y perfil. Y a la derecha, los 55 KPIs ya calculados por año y grupo."

**Si preguntan:**
- **¿Por qué es una estrella?** Cada hecho se une directo a sus dimensiones, sin cadenas. Al compartir varias tablas las mismas dimensiones, también se le llama constelación.
- **¿Qué es `dim_perfil`?** Los grupos para comparar, como tamaño del equipo o quintil de autonomía. Son 919 combinaciones.
- **¿Por qué el mes solo se une al SIAF?** Es la única fuente mensual; las otras son anuales.
- **¿Y la auditoría?** Es un modelo aparte, porque describe corridas y no municipalidades: lámina 23.

**Pasa a la 10:** "Ahora véanlo en vivo."

## Lámina 10 · En vivo: Auditoría B y Auditoría A (3 min)

**Haz:** cambia a Streamlit.

1. **Auditoría B, gráfico "¿A dónde va cada fila de Bronze?"**
   > "Aquí está el recorrido: en azul, lo que usamos; el resto, lo que quedó fuera."
2. **Auditoría B, panel "¿Qué quedó fuera o se marcó, y por qué?"** Elige *Cuarentena*.
   > "Nada queda fuera sin motivo. Estas 9 filas traen comillas mal cerradas; son comentarios, ninguna afecta un KPI."
3. **Auditoría A, tarjeta de concordancia y tabla de registros a revisar.**
   > "El predial que declaran al SISMEPRE y el del SIAF coinciden en 99,8 %. Y aquí están los 137 registros a revisar, con su motivo."

**Si preguntan:**
- **¿Las devoluciones son errores?** No. Son 42 339 filas negativas del SIAF en 2020–2026; se conservan, porque borrarlas inflaría el ingreso.

**Si falla la demo:** láminas 21 y 22, o los desplegables del `.md`.

**Pasa a los dashboards:** "Con datos confiables, sigamos el dinero."

---

# 3. Dashboards

## Dashboards en vivo

Van **entre las láminas 10 y 11**. Cada uno dura 3 minutos: **pregunta → cifra → qué sorprende → qué recomienda**. Usa 2025 y agrega un hallazgo tuyo, por ejemplo filtrando tu distrito. Si falla la demo: láminas 15 a 20, o los desplegables del `.md`.

### Dashboard 1 · Panorama financiero

**Señala:** tarjeta de autonomía → barras por clasificación → mapa.

> "¿Dependen de otros? Sí: solo el 30,5 % del ingreso es propio. En los distritos rurales es 4,3 %. Y al comparar cada municipalidad con las de su tipo, en Loreto solo el 13 % supera a su grupo; en Madre de Dios, el 82 %. Recomendamos comparar entre similares, no con Lima."

- **Busca lo tuyo:** ¿cómo está tu departamento en el mapa?
- **Si preguntan qué pasa si baja el canon:** los distritos G son los más expuestos, porque es el 59 % de su ingreso.

**Pasa al 2:** "Si dependen tanto, ¿cobran bien sus impuestos?"

### Dashboard 2 · Gestión tributaria

**Señala:** tarjeta del predial → barras de autonomía según prácticas.

> "¿Cobran sus impuestos? El predial llegó a 3 148 millones, 7,5 % más que en 2024. Lo que sorprende: las que aplican 4 a 6 buenas prácticas tienen una autonomía mediana de 34 %; las de 0 a 1, de 7 %. Pero solo el 16 % aplica cuatro o más. Recomendamos empezar por las que no piden más personal, como segmentar la deuda."

- **Busca lo tuyo:** filtra tu distrito y mira su historia.
- **Si preguntan si las prácticas causan la autonomía:** no se puede afirmar; las que las aplican suelen ser también más urbanas.
- **Si preguntan por qué el predial pesa más en D que en C:** en Lima (C) los arbitrios también son altos y reparten el peso.

**Pasa al 3:** "Para cobrar el predial hay que saber qué predios existen."

### Dashboard 3 · Catastro y fiscalización

**Señala:** tarjeta de cobertura → barras por tamaño del equipo → brecha catastral.

> "¿Conocen sus predios? Poco: se fiscaliza el 4,5 % al año, así que revisarlos todos tomaría unos 22 años. El 76 % tiene área de catastro, pero solo el 3 % tiene un plan. Recomendamos fijar metas de plan catastral."

- **Busca lo tuyo:** ¿en qué clasificación es mayor la brecha?
- **Si preguntan si ayuda tener más personal:** con 15 o más personas fiscaliza el 83 %; con 0 a 1, el 5 %. Es una asociación.

**Pasa al 4:** "Conocer el predio no basta: hay que cobrarlo."

### Dashboard 4 · Cobranza y morosidad

**Señala:** tarjeta de cobranza → línea de deuda en meses → área coactiva.

> "¿Cobran lo que emiten? Cada vez mejor: 73 %, frente a 51 % en 2020. La deuda bajó de casi 10 a 5 meses de predial. El reto está en los distritos E y F, que cobran 37 % y 45 %. Ahí recomendamos reforzar la cobranza."

- **Busca lo tuyo:** ¿cuánto cobra tu clasificación?
- **Si preguntan por qué en B y D recuperan más las que no tienen área coactiva:** son pocos casos, 29 en B y 17 en D; hay que investigarlo antes de recomendar.

**Pasa al 5:** "Eso es el predial. ¿Y los servicios?"

### Dashboard 5 · Servicios y arbitrios

**Señala:** tarjeta de arbitrios → tabla de colores → los tres paneles.

> "¿Cobran por sus servicios? Pocas. El 91 % cuida áreas verdes, pero solo el 21 % de ellas cobra por hacerlo. En limpieza, el 34 %; en serenazgo, el 28 %. Recomendamos que los distritos actualicen su ordenanza de arbitrios, empezando por limpieza."

- **Busca lo tuyo:** la brecha de serenazgo entre las menos y las más autónomas creció de 31 a 39 puntos.
- **Si preguntan si las demás dan el servicio gratis:** no necesariamente; pueden pagarlo con otros ingresos.

**Pasa al 6:** "¿Tienen al menos herramientas para cobrar mejor?"

### Dashboard 6 · Digitalización y gestión

**Señala:** tarjeta de canales → barras de canales → uso del sistema del MEF.

> "¿Tienen herramientas? El 62 % tiene un canal digital, pero casi siempre es una mesa de partes: solo el 3,5 % permite pagar por su web. Y apenas el 18 % usa el sistema de recaudación gratuito del MEF. Recomendamos pasar de recibir documentos a recibir pagos."

- **Busca lo tuyo:** ¿qué clasificación usa más el sistema del MEF?
- **Si preguntan por Yape o Plin:** el 8,8 % acepta pagos por billetera digital.

**Pasa a la 11:** "¿Qué nos dice todo esto junto?"

## Lámina 11 · Conclusión: la gestión también cuenta, no solo la riqueza (1 min 30 s)

**Señala:** cada cifra con la recomendación de abajo.

> "La riqueza del lugar pesa, pero la gestión también cuenta, y ahí sí se puede actuar. Tres recomendaciones al MEF: primero, dar asistencia técnica a las de 0 a 1 prácticas. Segundo, pasar de tener un área de catastro a tener un plan. Tercero, difundir el sistema gratuito, que hoy usa solo el 18 %."

**Si preguntan:**
- **¿Está probado que así recaudarían más?** No. Son asociaciones; lo siguiente sería un piloto.

**Pasa a la 12:** "Para terminar, qué aprendimos."

---

# 4. Lecciones aprendidas

## Lámina 12 · Construimos antes de decidir qué medir, y hubo que rehacer (2 min)

**Señala:** la línea de tiempo; detente en el 22 de noviembre y en el 9 de diciembre.

> "La indicación era empezar por las métricas, y lo hicimos al revés. El 22 de noviembre cerramos Silver del RENAMU solo con finanzas. Cuando definimos los KPIs, pedían personal y servicios. Hubo que rehacerlo, y recién quedó el 9 de diciembre: 17 días."

**Pasa a la 13:** "De ahí salen cuatro lecciones."

## Lámina 13 · Cuatro lecciones que nos llevamos (2 min 30 s)

**Señala:** una fila por vez.

> "Uno: primero los KPIs, después los datos. Dos: cerrar una fuente antes de abrir otra. Tres: los códigos cambian cada año, así que Silver va en dos pasos, analizar y luego limpiar. Cuatro: automatizar y buscar atípicos desde el inicio. Por ejemplo, un error de 245 millones en Jayanca bajaba la cobranza de los distritos F a 7 %; la real era 46 %."

**Si preguntan:**
- **¿Airflow habría evitado rehacer el RENAMU?** No, eso fue planificación. Nos habría ahorrado correr los notebooks a mano.
- **¿Por qué no lo usaron?** Hoy un solo comando corre todo en 10 minutos. Airflow sumaría horario, reintentos y avisos.

**Pasa a la 14:** "En una frase:"

## Lámina 14 · No nos faltó herramienta, nos faltó orden (30 s)

**Señala:** los cinco pasos.

> "No nos faltó herramienta, nos faltó orden. Primero qué medir, luego qué datos, y recién ahí construir. Gracias. ¿Preguntas?"

---

# Antes de exponer

- [ ] Usar **una sola PC** con los datos ya cargados: volver a correr todo puede cambiar las cifras de 2026.
- [ ] Abrir los dashboards con `ver_dashboards.bat` (Windows), en el año 2025.
- [ ] Dejar dos pestañas: el dashboard 1 y la Auditoría B.
- [ ] Decidir quién expone cada dashboard.
- [ ] Ensayar con cronómetro.

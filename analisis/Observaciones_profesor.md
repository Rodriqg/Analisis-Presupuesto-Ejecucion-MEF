# Observaciones del profesor (exposición final, 11/12/2026)

Resultado: **aprobado**. Dejó dos mejoras para los dashboards:

## 1. Formato de los números

Mostrar los miles con separador: **1,000** trabajadores y no 1000 (o 1 000). Aplicarlo igual en todas las tarjetas, ejes y etiquetas.

## 2. Normalizar las brechas por población

En **Recaudación predial por trabajador de rentas, por clasificación** (Dashboard 2, KPI 2.1), Lima (C) sale muy por encima del resto: en 2025, S/ 464 mil frente a S/ 21–181 mil en los demás grupos. La comparación queda dominada por el tamaño de cada municipalidad.

Propuesta: medir también **por habitante o por cada 100 mil habitantes**, por ejemplo:
- trabajadores de rentas por cada 100 mil habitantes;
- predial recaudado por habitante.

Para eso falta una fuente de población por distrito (INEI), que hoy no está en el modelo. Como cambia cada año, entraría en `fact_municipalidad_anio`.

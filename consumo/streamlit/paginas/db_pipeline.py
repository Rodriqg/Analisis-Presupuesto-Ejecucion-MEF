"""Auditoría B — Recorrido de los datos por el pipeline (modelo aud_* de Gold)."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import comun as c

c.cabecera("Auditoría B · Recorrido de los datos por el pipeline",
           "¿Qué pasó con cada fila desde la descarga hasta Gold, qué reglas se cumplieron y qué quedó marcado para revisar?",
           fuentes="Bitácora del pipeline · modelo aud_* de Gold")

ej, vol, ver = c.aud("aud_dim_ejecucion"), c.aud("aud_fact_volumen"), c.aud("aud_fact_verificacion")
regla, tabla, alerta = c.aud("aud_dim_regla"), c.aud("aud_dim_tabla"), c.aud("aud_fact_alerta")
ult = ej[ej["es_ultima"] & ej["vigente"]]                       # la última ejecución vigente de cada notebook
FUENTES = {"Todas": None, "SIAF": "F1", "SISMEPRE": "F2", "RENAMU": "F3"}

f1, _ = st.columns([1, 3])
nombre_fuente = f1.selectbox("Fuente", list(FUENTES), key="db_fuente")
fuente = FUENTES[nombre_fuente]


def de_fuente(d: pd.DataFrame) -> pd.DataFrame:
    return d if fuente is None or "fuente" not in d else d[d["fuente"] == fuente]


v_ult = de_fuente(vol.merge(ult[["run_id", "capa"]], on=["run_id", "capa"]))
x_ult = ver.merge(ult[["run_id", "capa", "notebook"]], on="run_id").merge(regla[["regla_id", "fuente", "descripcion", "severidad", "accion"]],
                                                                         on="regla_id", how="left")
x_ult = x_ult if fuente is None else x_ult[x_ult["fuente"].isin([fuente, "TODAS", "todas"])]
al = de_fuente(alerta)
al = al[al["anio"].between(2020, 2026)]
DEVOLUCIONES = "SLV-F1-007"                                      # devoluciones del SIAF: normales, se cuentan aparte
n_dev = al.loc[al["regla_id"] == DEVOLUCIONES, "filas"].sum()
al_todas = al
al = al[al["regla_id"] != DEVOLUCIONES]
cuarentena = de_fuente(c.aud("aud_fact_cuarentena"))

# Recorrido de las filas de Bronze: las que salen, con su motivo (embudo de aud_fact_paso)
SALIDAS = {"fuera_del_periodo": ("Fuera del período", "#f5b183"), "fuera_de_alcance": ("Fuera de alcance", c.NARANJA),
           "descartada": ("Repetidas o sin valores", "#9a9a9a"), "cuarentena": ("Cuarentena", c.ROJO)}
TABLAS = {"siaf_ingreso": "SIAF", "siaf_municipal": "SIAF", "renamu_municipal": "RENAMU", "sismepre_cuestionario": "SISMEPRE · cuestionario",
          "sismepre_esat": "SISMEPRE · ESAT", "sismepre_entidad": "SISMEPRE · meta predial", "mef_clasificacion": "MEF · clasificación"}
paso = de_fuente(c.aud("aud_fact_paso"))
paso = paso[paso["run_id"].isin(ult["run_id"]) & paso["tabla_destino"].isin(list(TABLAS))].copy()
paso["dato"] = paso["tabla_destino"].map(TABLAS)
cruda = paso[(paso["capa_origen"] == "bronze") & (paso["orden"] == 1)].groupby("dato")["filas_antes"].sum()
sale = paso[paso["tipo"].isin(list(SALIDAS))]

# ── Tarjetas ────────────────────────────────────────────────────────────────
t = st.columns(4)
with t[0]:
    fin = ult["fin_utc"].max()
    c.tarjeta("Última actualización", fin.tz_convert("America/Lima").strftime("%d/%m/%Y") if pd.notna(fin) else "—",
              f"{len(ult)} notebooks con su última ejecución vigente")
with t[1]:
    ok = int((x_ult["estado"] == "OK").sum())
    c.tarjeta("Reglas que se cumplen", f"{ok} de {len(x_ult)}",
              f"en las últimas ejecuciones · {int((x_ult['estado'] == 'DETENIDO').sum())} detuvieron el proceso")
with t[2]:
    c.tarjeta("Filas con alerta", c.num(al["filas"].sum()),
              "entran a Silver marcadas para revisar, 2020–2026"
              + (f" · sin contar {c.num(n_dev)} devoluciones del SIAF, que son normales" if n_dev else ""))
with t[3]:
    cuar = v_ult["filas_cuarentena"].fillna(0).sum()
    c.tarjeta("Filas en cuarentena", c.num(cuar), "dañadas: no entran a Silver y se guardan aparte")
st.markdown('<span class="nota">Sale de la bitácora que escribe cada notebook (data/gold/bitacora_ejecuciones.jsonl), '
            'modelada en Gold como aud_dim_* y aud_fact_*.</span>', unsafe_allow_html=True)

# ── Fila 1 ──────────────────────────────────────────────────────────────────
g1, g2 = st.columns(2)

with g1, st.container(border=True):
    c.titulo_grafico("¿A dónde va cada fila de Bronze?", "De lo descargado, qué parte entra al análisis (2020–2026) y qué queda fuera.")
    if cruda.empty:
        st.info("Sin recorrido de filas para esta fuente.")
    else:
        s = sale.pivot_table(index="dato", columns="tipo", values="filas", aggfunc="sum").reindex(index=cruda.index, columns=list(SALIDAS)).fillna(0).astype(float)
        s["usadas"] = cruda.astype(float) - s.sum(axis=1)
        s = s.loc[cruda.sort_values().index]
        fig = go.Figure()
        for col, (n, color) in [("usadas", ("Usadas", c.AZUL)), *SALIDAS.items()]:
            if s[col].sum() == 0:
                continue
            pct = 100 * s[col] / cruda[s.index].astype(float)
            fig.add_trace(go.Bar(y=s.index, x=pct, orientation="h", name=n, marker=dict(color=color, line=dict(color="white", width=1)),
                                 customdata=np.stack([s[col], cruda[s.index].astype(float)], axis=1),
                                 text=[c.fmt(p, "porcentaje", 0) if p >= 9 else "" for p in pct], textposition="inside", textangle=0,
                                 insidetextanchor="middle", textfont=dict(color=c.TEXTO if col == "fuera_del_periodo" else "white"),
                                 hovertemplate=f"%{{y}} · {n}: %{{customdata[0]:,.0f}} de %{{customdata[1]:,.0f}} filas (%{{x:.1f}} %)<extra></extra>"))
        c.estilo(fig, alto=360, leyenda=True)
        fig.update_layout(barmode="stack", bargap=0.3, margin=dict(t=60, r=20), legend=dict(traceorder="normal"))
        fig.update_xaxes(range=[0, 100], ticksuffix=" %", showgrid=True, gridcolor=c.REJILLA)
        fig.update_yaxes(tickfont=dict(size=12, color=c.TEXTO))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with g2, st.container(border=True):
    c.titulo_grafico("Reglas de calidad en las últimas ejecuciones, por capa",
                     "OK = se cumple; alerta = entra marcada; cuarentena = se aparta; detenido = no se escribe.")
    if x_ult.empty:
        st.info("Sin verificaciones para esta fuente.")
    else:
        cap = ["bronze", "silver", "gold"]
        fig = go.Figure()
        for est, color in [("OK", c.BUENO), ("ALERTA", c.NARANJA), ("CUARENTENA", c.ROJO), ("DETENIDO", "#7a0000")]:
            n = x_ult[x_ult["estado"] == est].groupby("capa").size().reindex(cap).fillna(0)
            if n.sum() == 0:
                continue
            fig.add_trace(go.Bar(x=[x.capitalize() for x in cap], y=n, name=est.capitalize(), marker=dict(color=color, line=dict(color="white", width=1)),
                                 text=[c.num(v) if v >= 3 else "" for v in n], textposition="inside", textangle=0, textfont=dict(color="white"),
                                 hovertemplate=f"%{{x}} · {est.lower()}: %{{y:.0f}} reglas<extra></extra>"))
        c.estilo(fig, alto=360, leyenda=True)
        fig.update_layout(barmode="stack", bargap=0.45, margin=dict(t=40))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
# ── Qué quedó fuera o se marcó, con ejemplos ──────────────────────────────────
# regla: (nombre corto, por qué pasa, qué se hizo)
EXPLICA = {
    "SLV-F1-007": ("Recaudado negativo (SIAF)", "Son devoluciones y correcciones de ingresos ya registrados.",
                   "Se conservan: borrarlas inflaría el ingreso."),
    "SLV-F2-006": ("Año sin los 12 meses (ESAT)", "La municipalidad no reportó todos los meses.",
                   "Se conserva, pero no entra a los KPIs de cobranza y recuperación."),
    "SLV-F2-005": ("Respuesta repetida (SISMEPRE)", "La municipalidad respondió el cuestionario más de una vez.", "Se usa la última respuesta."),
    "SLV-F1-009": ("Montos incoherentes en el año (SIAF)", "Una devolución deja negativo un total, o una parte mayor que su total.",
                   "Se conservan: son reales y casi no mueven los KPIs."),
    "SLV-F2-007": ("Valor atípico (SISMEPRE)", "Cifra muy fuera de rango. En municipalidades grandes puede ser correcta.",
                   "Se marca; si es imposible, sale del KPI que distorsiona (Auditoría A)."),
    "SLV-F1-005": ("Fila repetida (SIAF)", "El mismo concepto aparece dos veces en el mes.", "Se sumaron los montos en una sola fila."),
    "SLV-F3-006": ("Ingreso negativo (RENAMU)", "La municipalidad lo declaró en negativo.", "Se conserva; ningún KPI usa ese dato."),
    "SLV-F3-008": ("Dato faltante (RENAMU)", "La municipalidad dejó el dato vacío.", "Se conserva vacío; ningún KPI usa ese dato."),
}
muestra = de_fuente(c.aud("aud_fact_muestra"))
por_regla = al_todas.groupby("regla_id")["filas"].sum().sort_values(ascending=False)
# Lo que sale por diseño: no es un error, se explica por motivo y no con ejemplos
FUERA = {"fuera_de_alcance": ("Fuera de alcance", "Son datos válidos, pero no son de municipalidades o no se pueden usar.", "No pasan a los KPIs. Siguen en Bronze."),
         "fuera_del_periodo": ("Fuera del período 2020–2026", "Son años anteriores al análisis.", "No pasan a los KPIs. Siguen guardados."),
         "descartada": ("Repetidas o sin valores", "El mismo dato viene en varias versiones, o el formulario llega vacío.", "Queda una sola versión de cada dato.")}
n_sale = sale.groupby("tipo")["filas"].sum()
MOTIVO = {"ediciones 2009–2020": "Ediciones 2009–2020, en varios archivos por módulo", "edición 2025, Formulario 02": "Municipalidades de centros poblados",
          "años 2009–2019": "Años 2009–2019", "gobierno nacional": "Gobierno nacional", "gobiernos regionales": "Gobiernos regionales",
          "mancomunidades": "Mancomunidades municipales", "texto libre": "Respuestas de texto libre (por privacidad)",
          "respuesta repetida": "Respuesta repetida: se usa la última"}
opciones = ((["cuarentena"] if len(cuarentena) else []) + [x for x in FUERA if n_sale.get(x, 0) > 0] + por_regla.index.tolist())


def nombre_alerta(x: str) -> str:
    return (f"**Cuarentena: fila dañada** · {c.num(len(cuarentena))}" if x == "cuarentena"
            else f"{FUERA[x][0]} · {c.num(n_sale[x])}" if x in FUERA
            else f"{EXPLICA[x][0] if x in EXPLICA else x} · {c.num(por_regla[x])}")


with st.container(border=True):
    c.titulo_grafico("¿Qué quedó fuera o se marcó, y por qué?", "Elige un tipo para ver el detalle. El número son filas.")
    if not opciones:
        st.info(f"Sin filas en cuarentena ni con alerta para {nombre_fuente}.")
    else:
        i1, i2 = st.columns([1, 2.6])
        sel = i1.radio("Tipo", opciones, format_func=nombre_alerta, key=f"db_tipo_{nombre_fuente}", label_visibility="collapsed")
        if sel == "cuarentena":
            porque, hecho = ("El archivo del MEF trae comillas mal cerradas y la fila no se puede leer bien.",
                             "Se apartaron. Son comentarios de texto libre: ningún KPI los usa." if not cuarentena["usada_en_kpi"].fillna(True).any()
                             else "Se apartaron. Alguna podría afectar un KPI: revisar.")
            q = pd.DataFrame({
                "Municipalidad": [f"{a.title()} ({c.nombre_depto(b)})" for a, b in zip(cuarentena["municipalidad"], cuarentena["departamento"])],
                "Año": cuarentena["anio_aplicacion"].astype(str), "Columna afectada": "respuesta (texto)", "Motivo": "Comillas mal cerradas",
                "¿Afecta un KPI?": cuarentena["usada_en_kpi"].map({True: "Sí", False: "No"}).fillna("Por revisar"),
                "Pregunta": cuarentena["pregunta"]})
        elif sel in FUERA:
            _, porque, hecho = FUERA[sel]
            m = sale[sale["tipo"] == sel].sort_values("filas", ascending=False)
            q = pd.DataFrame({"Dato": m["dato"], "Qué quedó fuera": [next((v for k, v in MOTIVO.items() if x.startswith(k)), x[:1].upper() + x[1:]) for x in m["motivo"]],
                              "Filas": [c.num(x) for x in m["filas"]],
                              "% de lo descargado": [c.fmt(100 * n / cruda[d], "porcentaje") for n, d in zip(m["filas"], m["dato"])]})
        else:
            _, porque, hecho = EXPLICA.get(sel, (sel, regla.set_index("regla_id")["descripcion"].get(sel, ""), "Se conserva y se marca."))
            m = muestra[muestra["regla_id"] == sel].sort_values("orden")
            q = pd.DataFrame({
                "Municipalidad": [f"{a.title()} ({c.nombre_depto(b)})" for a, b in zip(m["municipalidad"], m["departamento"])],
                "Año": m["anio"].astype(str), "Columna afectada": m["columna"], "Valor": m["valor"], "Detalle": m["detalle"]})
        with i2:
            st.markdown(f"**Por qué pasa:** {porque}  \n**Qué se hizo:** {hecho}")
            st.dataframe(q, hide_index=True, width="stretch")
            if sel in EXPLICA:
                st.caption(f"Muestra de {len(q)} casos. Las alertas se cuentan entre 2020 y 2026.")

# ── Ejecuciones ─────────────────────────────────────────────────────────────
with st.container(border=True):
    c.titulo_grafico("Ejecuciones de cada notebook",
                     "Cada punto es una corrida; el punto grande es la última vigente (la que alimenta los dashboards).")
    e = ej[ej["vigente"]].dropna(subset=["fin_utc"]).copy()
    e["fin"] = e["fin_utc"].dt.tz_convert("America/Lima")
    orden = e.sort_values("capa", key=lambda s: s.map({"bronze": 0, "silver": 1, "gold": 2}))["notebook"].drop_duplicates().tolist()
    fig = go.Figure()
    for capa, color in [("bronze", "#a26a2a"), ("silver", "#8c96a3"), ("gold", "#d4a017")]:
        x = e[e["capa"] == capa]
        if x.empty:
            continue
        fig.add_trace(go.Scatter(x=x["fin"], y=x["notebook"], mode="markers", name=capa.capitalize(),
                                 marker=dict(size=[15 if u else 8 for u in x["es_ultima"]], color=color, line=dict(color="white", width=1.5),
                                             opacity=[1 if u else 0.55 for u in x["es_ultima"]]),
                                 customdata=np.stack([x["run_id"], x["duracion_min"].fillna(np.nan)], axis=1),
                                 hovertemplate="%{y}<br>%{x|%d/%m/%Y %H:%M}<br>%{customdata[0]}<br>%{customdata[1]:.1f} min<extra></extra>"))
    c.estilo(fig, alto=340, leyenda=True)
    fig.update_yaxes(categoryorder="array", categoryarray=orden[::-1], tickfont=dict(size=11, color=c.TEXTO))
    fig.update_xaxes(showgrid=True, gridcolor=c.REJILLA)
    fig.update_layout(margin=dict(t=40))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

st.caption(f"Tablas vigentes del modelo: {int(tabla['vigente'].sum())} · reglas en el catálogo: {len(regla)} · "
           f"ejecuciones registradas: {len(ej)}.")

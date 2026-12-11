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

f1, f2 = st.columns([1, 3])
fuente = FUENTES[f1.selectbox("Fuente", list(FUENTES), key="db_fuente")]
anios = f2.slider("Años de las alertas", 2020, 2026, (2020, 2026), key="db_anios")


def de_fuente(d: pd.DataFrame) -> pd.DataFrame:
    return d if fuente is None or "fuente" not in d else d[d["fuente"] == fuente]


v_ult = de_fuente(vol.merge(ult[["run_id", "capa"]], on=["run_id", "capa"]))
x_ult = ver.merge(ult[["run_id", "capa", "notebook"]], on="run_id").merge(regla[["regla_id", "fuente", "descripcion", "severidad", "accion"]],
                                                                         on="regla_id", how="left")
x_ult = x_ult if fuente is None else x_ult[x_ult["fuente"].isin([fuente, "TODAS", "todas"])]
al = de_fuente(alerta)
al = al[al["anio"].between(*anios)]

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
              f"entran a Silver marcadas para revisar · {al['regla_id'].nunique()} reglas, {anios[0]}–{anios[1]}")
with t[3]:
    cuar = v_ult["filas_cuarentena"].fillna(0).sum()
    c.tarjeta("Filas en cuarentena", c.num(cuar), "dañadas: no entran a Silver y se guardan aparte")
st.markdown('<span class="nota">Sale de la bitácora que escribe cada notebook (data/gold/bitacora_ejecuciones.jsonl), '
            'modelada en Gold como aud_dim_* y aud_fact_*.</span>', unsafe_allow_html=True)

# ── Fila 1 ──────────────────────────────────────────────────────────────────
g1, g2 = st.columns(2)

with g1, st.container(border=True):
    c.titulo_grafico("¿A dónde va cada fila de Bronze? Tablas de Silver",
                     "Carga cruda repartida en usadas, descartadas (otra versión del dato), cuarentena y fuera del período 2020–2026.")
    s = v_ult[(v_ult["capa"] == "silver") & v_ult["filas_carga_cruda"].notna()].drop_duplicates("tabla_id").copy()
    if s.empty:
        st.info("Sin tablas con recorrido de filas para esta fuente.")
    else:
        for col in ["filas_carga_cruda", "filas_usadas", "filas_descartadas", "filas_cuarentena", "filas_fuera_de_alcance"]:
            s[col] = s[col].astype("Float64").fillna(0).astype(float)
        s["filas_usadas"] = np.where(s["filas_usadas"] > 0, s["filas_usadas"],
                                     s["filas_carga_cruda"] - s["filas_descartadas"] - s["filas_cuarentena"] - s["filas_fuera_de_alcance"])
        s = s.sort_values("filas_carga_cruda")
        fig = go.Figure()
        for col, n, color in [("filas_usadas", "Usadas", c.AZUL), ("filas_descartadas", "Descartadas", "#9a9a9a"),
                              ("filas_cuarentena", "Cuarentena", c.ROJO), ("filas_fuera_de_alcance", "Fuera del período", c.NARANJA)]:
            pct = 100 * s[col] / s["filas_carga_cruda"]
            fig.add_trace(go.Bar(y=s["tabla"], x=pct, orientation="h", name=n, marker=dict(color=color, line=dict(color="white", width=1)),
                                 customdata=np.stack([s[col], s["filas_carga_cruda"]], axis=1),
                                 text=[c.fmt(p, "porcentaje", 0) if p >= 6 else "" for p in pct], textposition="inside", textangle=0,
                                 textfont=dict(color="white"),
                                 hovertemplate=f"%{{y}} · {n}: %{{customdata[0]:,.0f}} de %{{customdata[1]:,.0f}} filas (%{{x:.1f}} %)<extra></extra>"))
        c.estilo(fig, alto=340, leyenda=True)
        fig.update_layout(barmode="stack", bargap=0.3, margin=dict(t=40))
        # Segmentos que existen pero miden < 1 % (p. ej. 9 filas en cuarentena): no se verían, se rotulan al lado
        for _, f_ in s.iterrows():
            chicos = [(n, f_[col], color) for col, n, color in [("filas_descartadas", "descartadas", "#7a7a7a"),
                      ("filas_cuarentena", "en cuarentena", c.ROJO), ("filas_fuera_de_alcance", "fuera del período", c.NARANJA)]
                      if 0 < f_[col] < 0.01 * f_["filas_carga_cruda"]]
            if chicos:
                fig.add_annotation(x=100, y=f_["tabla"], xanchor="left", xshift=6, showarrow=False, align="left",
                                   text="<br>".join(f'<span style="color:{col}">●</span> {c.num(v)} {n}' for n, v, col in chicos),
                                   font=dict(size=11, color=c.TEXTO))
        fig.update_layout(margin=dict(r=130 if any(0 < v < 0.01 * t for col in ["filas_descartadas", "filas_cuarentena", "filas_fuera_de_alcance"]
                                                   for v, t in zip(s[col], s["filas_carga_cruda"])) else 20))
        fig.update_xaxes(range=[0, 100], ticksuffix=" %", showgrid=True, gridcolor=c.REJILLA)
        fig.update_yaxes(tickfont=dict(size=12, color=c.TEXTO))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with g2, st.container(border=True):
    c.titulo_grafico("Reglas de calidad en las últimas ejecuciones, por capa",
                     "OK = se cumple; alerta = la fila entra marcada; cuarentena = la fila se aparta; detenido = el notebook no escribe.")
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
        c.estilo(fig, alto=300, leyenda=True)
        fig.update_layout(barmode="stack", bargap=0.45, margin=dict(t=40))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        fallas = x_ult[x_ult["estado"] != "OK"].sort_values(["capa", "regla_id"])
        with st.expander(f"Ver las {len(fallas)} reglas que no salieron OK"):
            st.dataframe(fallas[["capa", "regla_id", "estado", "filas_fallidas", "descripcion"]].rename(columns={
                "capa": "Capa", "regla_id": "Regla", "estado": "Estado", "filas_fallidas": "Filas", "descripcion": "Qué revisa"}),
                hide_index=True, width="stretch")

# ── Fila 2 ──────────────────────────────────────────────────────────────────
g3, g4 = st.columns(2)

with g3, st.container(border=True):
    c.titulo_grafico(f"Filas con alerta por regla y año, {anios[0]}–{anios[1]}",
                     "Cada celda = filas que entraron a Silver marcadas por esa regla. Color en escala logarítmica.")
    if al.empty:
        st.info("Sin alertas para esta fuente y años.")
    else:
        m = al.groupby(["regla_id", "anio"])["filas"].sum().unstack(fill_value=0)
        m = m.reindex(columns=range(anios[0], anios[1] + 1), fill_value=0)
        desc = regla.set_index("regla_id")["descripcion"].reindex(m.index).fillna("").str.slice(0, 80)
        z = np.log10(m.values.astype(float) + 1)
        fig = go.Figure(go.Heatmap(z=z, x=[str(a) for a in m.columns], y=m.index, xgap=2, ygap=2,
                                   colorscale=[[0, "#f4f6f9"], [0.35, c.SECUENCIAL[1]], [1, c.SECUENCIAL[6]]],
                                   text=[[c.num(v) if v else "" for v in fila] for fila in m.values], texttemplate="%{text}",
                                   textfont=dict(size=11), customdata=np.repeat(desc.to_numpy(dtype=object)[:, None], m.shape[1], axis=1),
                                   hovertemplate="%{y} · %{x}: %{text} filas<br>%{customdata}<extra></extra>", showscale=False))
        c.estilo(fig, alto=max(260, 40 * len(m) + 60))
        fig.update_yaxes(autorange="reversed", tickfont=dict(size=11, color=c.TEXTO), showgrid=False)
        fig.update_xaxes(side="top")
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with g4, st.container(border=True):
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

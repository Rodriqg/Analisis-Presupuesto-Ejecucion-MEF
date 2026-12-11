"""Auditoría A — Calidad y consistencia de los datos (KPIs A.1 a A.5)."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import comun as c
from src import kpis

ANIOS = list(range(2020, 2026))

c.cabecera("Auditoría A · Calidad y consistencia de los datos",
           "¿Los datos de las tres fuentes están completos y son coherentes entre sí?")
f = c.filtros(ANIOS, 2025, "da")
B = c.base().filtrar(f["ubigeos"])
BG = c.base().filtrar(f["ubigeos_geo"])
A = f["anio"]
K = {i: c.kpi(i) for i in ["A.1a", "A.1b", "A.1c", "A.2", "A.2b", "A.3", "A.4", "A.4a", "A.4b", "A.5"]}
elegida = None if f["clasificacion"] == "Todas" else f["clasificacion"]

if B.B.empty:
    st.warning("No hay municipalidades con esos filtros.")
    st.stop()


def previo(v_ant, unidad):
    return f"{A - 1}: {c.fmt(v_ant, unidad)}" if not pd.isna(v_ant) else "sin año anterior"


# ── Tarjetas ────────────────────────────────────────────────────────────────
tres = kpis.valor_total(K["A.1c"], B, A)
con = kpis.valor_total(K["A.2"], B, A)
dif = kpis.valor_total(K["A.2b"], B, A)
rev = kpis.valor_total(K["A.4"], B, A)
rev_ant = kpis.valor_total(K["A.4"], B, A - 1)["valor"] if A > ANIOS[0] else np.nan

t = st.columns(3)
with t[0]:
    c.tarjeta("Municipalidades en las tres fuentes", c.fmt(tres["valor"], "porcentaje"),
              f"{c.num(tres['numerador'])} de {c.num(tres['denominador'])} del SIAF están también en el RENAMU y el ESAT")
with t[1]:
    c.tarjeta("Concordancia del predial ESAT ÷ SIAF", c.fmt(con["valor"], "porcentaje"),
              f"{c.fmt(con['numerador'], 'soles')} frente a {c.fmt(con['denominador'], 'soles')} · "
              f"{c.num(dif['valor'])} difieren en más de 10 %" if con["n_municipalidades"] else "Sin municipalidades con el año completo en el ESAT.",
              meta=None if pd.isna(con["valor"]) else bool(95 <= con["valor"] <= 105), meta_texto="entre 95 % y 105 %")
with t[2]:
    c.tarjeta("Registros a revisar", c.num(rev["valor"]),
              f"valores fuera de lo esperado (se confirman con la fuente) · {previo(rev_ant, 'municipalidades')}",
              meta=None if pd.isna(rev_ant) else bool(rev["valor"] <= rev_ant), meta_texto=f"no subir frente a {A - 1}")
st.markdown(f'<span class="nota">{f["texto"]} · Esta página no evalúa a las municipalidades: revisa si los datos que usan los '
            f'6 dashboards son confiables.</span>', unsafe_allow_html=True)

# ── Fila 1 ──────────────────────────────────────────────────────────────────
g1, g2 = st.columns(2)

with g1, st.container(border=True):
    c.titulo_grafico("Cobertura del cruce entre fuentes, 2020–2025",
                     f"Ámbito: {f['texto']}. Meta: RENAMU 100 %; ESAT no bajar. Las tres fuentes dependen de la meta del predial.")
    s = pd.DataFrame([{"anio": a, **{i: kpis.valor_total(K[i], B, a)["valor"] for i in ("A.1a", "A.1b", "A.1c")}} for a in ANIOS])
    fig = go.Figure()
    for i, n, color in [("A.1a", "SIAF en el RENAMU", c.AZUL), ("A.1b", "Meta del predial en el ESAT", c.NARANJA),
                        ("A.1c", "En las tres fuentes", c.AGUA)]:
        fig.add_trace(go.Scatter(x=s["anio"], y=s[i], name=n, mode="lines+markers", line=dict(color=color, width=2.5),
                                 marker=dict(size=[13 if a == A else 8 for a in s["anio"]], line=dict(color="white", width=2)),
                                 hovertemplate=f"{n}<br>%{{x}}: %{{y:.1f}} %<extra></extra>"))
        u = s[i].dropna()
        if len(u):
            fig.add_annotation(x=s.loc[u.index[-1], "anio"], y=u.iloc[-1], text=c.fmt(u.iloc[-1], "porcentaje", 0), showarrow=False,
                               xanchor="left", xshift=10, font=dict(color=c.TEXTO, size=12))
    fig.add_hline(y=100, line=dict(color=c.TEXTO_2, width=1, dash="dot"))
    c.estilo(fig, alto=340, eje_pct=True, leyenda=True)
    fig.update_layout(hovermode="x unified", margin=dict(t=50, r=50))
    fig.update_xaxes(tickmode="array", tickvals=ANIOS)
    fig.update_yaxes(range=[0, 108])
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with g2, st.container(border=True):
    c.titulo_grafico(f"Concordancia del predial entre el ESAT y el SIAF, por clasificación, {A}",
                     "Predial según el ESAT ÷ predial según el SIAF (año completo). Banda = meta 95–105 %.")
    g = kpis.por_grupo(K["A.2"], BG, A, "clasificacion").dropna(subset=["valor"])
    if g.empty:
        st.info("Sin municipalidades con el año completo en el ESAT en esta selección.")
    else:
        y = g["grupo"].map(c.corto)[::-1]
        g = g.iloc[::-1]
        dentro = g["valor"].between(95, 105)
        fig = go.Figure()
        fig.add_vrect(x0=95, x1=105, fillcolor="#e3f1e5", line_width=0, layer="below")
        fig.add_vline(x=100, line=dict(color=c.BUENO, width=1, dash="dot"))
        fig.add_trace(go.Scatter(x=g["valor"], y=y, mode="markers+text",
                                 marker=dict(size=15, color=[c.AZUL if d else c.ROJO for d in dentro], line=dict(color="white", width=2),
                                             opacity=[1 if elegida in (None, x) else 0.35 for x in g["grupo"]]),
                                 text=[c.fmt(v, "porcentaje") for v in g["valor"]], textposition="middle right", textfont=dict(color=c.TEXTO),
                                 customdata=np.stack([g["numerador"] / 1e6, g["denominador"] / 1e6, g["n_municipalidades"]], axis=1),
                                 hovertemplate="%{y}: %{x:.1f} %<br>ESAT S/ %{customdata[0]:,.1f} M · SIAF S/ %{customdata[1]:,.1f} M"
                                               "<br>%{customdata[2]} municipalidades<extra></extra>", showlegend=False))
        lo, hi = min(80, g["valor"].min() - 5), max(120, g["valor"].max() + 12)
        c.estilo(fig, alto=340)
        fig.update_xaxes(range=[lo, hi], ticksuffix=" %", showgrid=True, gridcolor=c.REJILLA)
        fig.update_yaxes(tickfont=dict(size=12, color=c.TEXTO), showgrid=False)
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        if A >= 2022:
            r3 = kpis.valor_total(K["A.3"], B, A)
            st.caption(f"Azul = dentro de la meta; rojo = fuera. Equipo de rentas SISMEPRE vs RENAMU: correlación "
                       f"{c.fmt(r3['valor'], 'indice')} en {c.num(r3['n_municipalidades'])} municipalidades (meta ≥ 0,9).")
        else:
            st.caption("Azul = dentro de la meta; rojo = fuera.")

# ── Fila 2 ──────────────────────────────────────────────────────────────────
g3, g4 = st.columns(2)

with g3, st.container(border=True):
    c.titulo_grafico("Registros a revisar por tipo, 2020–2025",
                     f"Ámbito: {f['texto']}. No son errores seguros: se confirman con la fuente. Meta: que no suban.")
    s = pd.DataFrame([{"anio": a, "a": kpis.valor_total(K["A.4a"], B, a)["valor"], "b": kpis.valor_total(K["A.4b"], B, a)["valor"]}
                      for a in ANIOS]).fillna(0)
    fig = go.Figure()
    for col, n, color in [("a", "Cobranza del año > 100 % de la emisión", c.AZUL), ("b", "Deuda por fiscalización > predial", c.NARANJA)]:
        fig.add_trace(go.Bar(x=s["anio"], y=s[col], name=n, marker=dict(color=color, line=dict(color="white", width=1)),
                             opacity=1, hovertemplate=f"{n}<br>%{{x}}: %{{y:.0f}}<extra></extra>"))
    tot = s["a"] + s["b"]
    fig.add_trace(go.Scatter(x=s["anio"], y=tot, mode="text", text=[f"<b>{c.num(v)}</b>" for v in tot], textposition="top center",
                             textfont=dict(color=c.TEXTO), hoverinfo="skip", showlegend=False, cliponaxis=False))
    c.estilo(fig, alto=340, leyenda=True)
    fig.update_layout(barmode="stack", bargap=0.35, margin=dict(t=50))
    fig.update_xaxes(tickmode="array", tickvals=ANIOS)
    fig.update_yaxes(range=[0, max(tot.max() * 1.2, 5)])
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with g4, st.container(border=True):
    c.titulo_grafico("Respuesta al cuestionario del SISMEPRE, 2022–2025",
                     f"Ámbito: {f['texto']}. Municipalidades que respondieron las 6 prácticas. Meta: no bajar.")
    s = pd.DataFrame([{"anio": a, **kpis.valor_total(K["A.5"], B, a)} for a in range(2022, 2026)])
    if s["valor"].fillna(0).sum() == 0:
        st.info("Ninguna municipalidad de la selección respondió el cuestionario.")
    else:
        fig = go.Figure(go.Scatter(x=s["anio"], y=s["valor"], mode="lines+markers+text", fill="tozeroy",
                                   fillcolor="rgba(37,125,224,0.15)", line=dict(color=c.AZUL, width=2.5),
                                   marker=dict(size=[14 if a == A else 9 for a in s["anio"]], color=c.AZUL, line=dict(color="white", width=2)),
                                   text=[f"<b>{c.num(v)}</b>" for v in s["valor"]], textposition="top center", textfont=dict(color=c.TEXTO),
                                   hovertemplate="%{x}: %{y:.0f} municipalidades<extra></extra>", cliponaxis=False))
        c.estilo(fig, alto=340)
        fig.update_xaxes(tickmode="array", tickvals=list(range(2022, 2026)), range=[2021.7, 2025.3])
        fig.update_yaxes(range=[0, s["valor"].max() * 1.25])
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.caption("Como el grupo que responde cambia cada año, los KPIs de prácticas y fiscalización no se comparan directamente entre años.")

# ── Verificación con Gold ───────────────────────────────────────────────────
if f["sin_filtro"]:
    fk = c.fact_kpi()
    ref = fk[fk["es_total"] & (fk["anio"] == A)].set_index("id_kpi")["valor"]
    vivos = {"A.1c": tres["valor"], "A.2": con["valor"], "A.4": rev["valor"]}
    ok = all(np.isclose(v, ref[i], rtol=1e-9) for i, v in vivos.items())
    st.caption(("✔ Las tarjetas coinciden con fact_kpi (Gold)." if ok else "✖ Las tarjetas NO coinciden con fact_kpi: revisar.")
               + " Con filtros, los KPIs se calculan en vivo con las mismas fórmulas (data/gold/kpis.yaml).")
else:
    st.caption("Con filtros, los KPIs se calculan en vivo con las fórmulas de data/gold/kpis.yaml.")

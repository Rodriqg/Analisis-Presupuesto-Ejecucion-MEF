"""Dashboard 6 — Digitalización y herramientas de gestión (KPIs 6.0 a 6.4)."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import comun as c
from src import kpis

ANIOS = list(range(2020, 2026))

c.cabecera("Dashboard 6 · Digitalización y herramientas de gestión",
           "¿Qué herramientas digitales y de control usan las municipalidades, y cómo se relacionan con sus ingresos propios?")
f = c.filtros(ANIOS, 2025, "d6")
B = c.base().filtrar(f["ubigeos"])
BG = c.base().filtrar(f["ubigeos_geo"])   # solo ubicación: para comparar clasificaciones
A = f["anio"]
K = {i: c.kpi(i) for i in ["6.0", "6.0a", "6.0b", "6.1", "6.1a", "6.1b", "6.1c", "6.2", "6.3", "6.4"]}
elegida = None if f["clasificacion"] == "Todas" else f["clasificacion"]
ambito = "Perú" if f["departamento"] == "Todos" else "Selección"
QUINTILES = ["Q1", "Q2", "Q3", "Q4", "Q5"]

if B.B.empty:
    st.warning("No hay municipalidades con esos filtros.")
    st.stop()


def vacio(g, texto="Sin datos para esta selección.") -> bool:
    if g is None or g.empty or g["valor"].isna().all():
        st.info(texto)
        return True
    return False


def ant(id_):
    return kpis.valor_total(K[id_], B, A - 1) if A > ANIOS[0] else {"valor": np.nan}


def previo(v_ant, unidad):
    return f"{A - 1}: {c.fmt(v_ant, unidad)}" if not pd.isna(v_ant) else "sin año anterior"


def sube(v, v_ant):
    return None if pd.isna(v) or pd.isna(v_ant) else bool(v >= v_ant)


# ── Tarjetas ────────────────────────────────────────────────────────────────
pt, pp, pl = (kpis.valor_total(K[i], B, A)["valor"] for i in ("6.0", "6.0a", "6.0b"))
pt_ant = ant("6.0")["valor"]
ca, ca_ant = kpis.valor_total(K["6.1"], B, A), ant("6.1")
sr, sr_ant = kpis.valor_total(K["6.3"], B, A), ant("6.3")

t = st.columns(3)
with t[0]:
    sub = previo(pt_ant, "personas")
    if pt and pt > 0:
        p_p = 100 * pp / pt
        sub += (f'<div style="display:flex;height:10px;border-radius:5px;overflow:hidden;margin:6px 0 4px 0">'
                f'<div style="width:{p_p:.1f}%;background:{c.AZUL}"></div><div style="width:{100 - p_p:.1f}%;background:{c.NARANJA}"></div></div>'
                f'<span style="color:{c.AZUL}">■</span> planilla {c.num(pp)} · <span style="color:{c.NARANJA}">■</span> locación {c.num(pl)}')
    c.tarjeta("Personal municipal", c.num(pt) if pt else "—", sub)
with t[1]:
    c.tarjeta("Con al menos un canal digital", c.fmt(ca["valor"], "porcentaje"),
              f"mesa de partes virtual o pago web · {previo(ca_ant['valor'], 'porcentaje')}",
              meta=sube(ca["valor"], ca_ant["valor"]), meta_texto=f"no bajar frente a {A - 1}")
with t[2]:
    c.tarjeta("Usan el sistema de recaudación del MEF", c.fmt(sr["valor"], "porcentaje"),
              f"{c.num(sr['numerador'])} de {c.num(sr['denominador'])} municipalidades · {previo(sr_ant['valor'], 'porcentaje')}",
              meta=sube(sr["valor"], sr_ant["valor"]), meta_texto=f"no bajar frente a {A - 1}")
st.markdown(f'<span class="nota">{f["texto"]} · Personal, canales, sistema del MEF y obras: RENAMU. Autonomía fiscal: SIAF.</span>',
            unsafe_allow_html=True)

# ── Fila 1 ──────────────────────────────────────────────────────────────────
g1, g2 = st.columns(2)

with g1, st.container(border=True):
    c.titulo_grafico(f"Canales digitales según autonomía fiscal, {A} (% de municipalidades)",
                     "Q1 = 20 % que menos genera por sí mismo; Q5 = 20 % que más. Meta: no bajar y acortar la distancia Q1–Q5.")
    fig = go.Figure()
    hay = False
    for i, n, color in [("6.1a", "Mesa de partes virtual", c.AZUL), ("6.1b", "Pago por página web", c.NARANJA),
                        ("6.1c", "Pago por billetera digital", c.AGUA)]:
        if i == "6.1c" and A < 2023:
            continue
        g = kpis.por_grupo(K[i], B, A, "quintil_autonomia")
        g = g[g["grupo"].isin(QUINTILES)]
        if g.empty:
            continue
        hay = True
        fig.add_trace(go.Bar(x=g["grupo"], y=g["valor"], name=n, marker=dict(color=color, cornerradius=3),
                             text=[c.fmt(v, "porcentaje", 0) for v in g["valor"]], textposition="outside", textfont=dict(size=10, color=c.TEXTO),
                             cliponaxis=False, customdata=np.stack([g["numerador"], g["denominador"]], axis=1),
                             hovertemplate=f"{n} · %{{x}}: %{{y:.1f}} %<br>%{{customdata[0]:.0f}} de %{{customdata[1]:.0f}}<extra></extra>"))
    if not hay:
        st.info("Sin datos para esta selección.")
    else:
        c.estilo(fig, alto=340, eje_pct=True, leyenda=True)
        fig.update_layout(barmode="group", bargap=0.25, bargroupgap=0.06, margin=dict(t=40))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        if A < 2023:
            st.caption("La billetera digital (Yape, Plin…) se pregunta desde 2023.")

with g2, st.container(border=True):
    c.titulo_grafico(f"Autonomía fiscal según canales digitales, {A}",
                     "Mediana de la autonomía según cuántos de los 2 canales tiene (mesa de partes virtual, pago web). Sin meta.")
    g = kpis.por_grupo(K["6.2"], B, A, "canales_digitales")
    if not vacio(g):
        g = g[g["grupo"].isin(["0", "1", "2"])]
        # Escalera: cada escalón es un número de canales; el ancho del texto dice cuántas municipalidades hay
        etiquetas = [f"{x} canal{'es' if x != '1' else ''}" for x in g["grupo"]]
        fig = go.Figure(go.Scatter(x=etiquetas, y=g["valor"], mode="lines+markers+text", line=dict(color=c.AZUL, width=3, shape="hv"),
                                   marker=dict(size=16, color=c.AZUL, line=dict(color="white", width=2)),
                                   text=[f"<b>{c.fmt(v, 'porcentaje')}</b><br>{c.num(n)} munic." for v, n in zip(g["valor"], g["n_municipalidades"])],
                                   textposition="top center", textfont=dict(color=c.TEXTO, size=12), cliponaxis=False,
                                   hovertemplate="%{x}: %{y:.1f} %<extra></extra>"))
        c.estilo(fig, alto=340, eje_pct=True)
        fig.update_yaxes(range=[0, max(g["valor"].max() * 1.35, 10)])
        fig.update_layout(margin=dict(t=30, l=30, r=30))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        dos = B.B[(B.B["anio"] == A) & (B.B["canales_digitales"] == "2")]
        if len(dos) and f["clasificacion"] == "Todas":
            top = dos["clasificacion"].value_counts()
            st.caption(f"Asociación, no causa: de las {c.num(len(dos))} con 2 canales, {c.num(top.iloc[0])} son de clasificación "
                       f"{top.index[0]}. Filtra por clasificación para comparar entre pares.")

# ── Fila 2 ──────────────────────────────────────────────────────────────────
g3, g4 = st.columns(2)

with g3, st.container(border=True):
    c.titulo_grafico(f"Uso del sistema de recaudación del MEF, por clasificación, {A}",
                     "% que usa el sistema gratuito del MEF; marca = año anterior. Meta: subir en E, F y G (sin sistema propio).")
    g = kpis.por_grupo(K["6.3"], BG, A, "clasificacion")
    if not vacio(g):
        g = g.dropna(subset=["valor"]).iloc[::-1]
        g_ant = kpis.por_grupo(K["6.3"], BG, A - 1, "clasificacion").set_index("grupo")["valor"] if A > ANIOS[0] else pd.Series(dtype=float)
        y = g["grupo"].map(c.corto)
        fig = go.Figure()
        fig.add_trace(go.Bar(y=y, x=[100] * len(g), orientation="h", marker=dict(color="#ececec", cornerradius=4), hoverinfo="skip",
                             showlegend=False, width=0.6))
        fig.add_trace(go.Bar(y=y, x=g["valor"], orientation="h", name=str(A), width=0.6,
                             marker=dict(color=[c.AZUL if elegida in (None, x) else c.CLARO for x in g["grupo"]], cornerradius=4),
                             customdata=np.stack([g["numerador"], g["denominador"]], axis=1),
                             hovertemplate="%{y}: %{x:.1f} %<br>%{customdata[0]:.0f} de %{customdata[1]:.0f}<extra></extra>"))
        fig.add_trace(go.Scatter(y=y, x=g["grupo"].map(g_ant), mode="markers", name=str(A - 1),
                                 marker=dict(symbol="line-ns", size=22, color=c.TEXTO, line=dict(width=3, color=c.TEXTO)),
                                 hovertemplate=f"%{{y}} · {A - 1}: %{{x:.1f}} %<extra></extra>"))
        fig.add_trace(go.Scatter(y=y, x=[102] * len(g), mode="text", text=[f"<b>{c.fmt(v, 'porcentaje', 0)}</b>" for v in g["valor"]],
                                 textposition="middle right", textfont=dict(color=c.TEXTO, size=12), hoverinfo="skip", showlegend=False))
        c.estilo(fig, alto=340, leyenda=True)
        fig.update_layout(barmode="overlay", margin=dict(t=36))
        fig.update_xaxes(range=[0, 116], ticksuffix=" %", showgrid=True, gridcolor=c.REJILLA, tickvals=[0, 20, 40, 60, 80, 100])
        fig.update_yaxes(tickfont=dict(size=12, color=c.TEXTO), showgrid=False)
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with g4, st.container(border=True):
    c.titulo_grafico(f"Verificación técnica de obras, por clasificación, {A}",
                     "Σ obras verificadas ÷ Σ licencias de edificación otorgadas. Meta: no bajar frente al año anterior.")
    g = kpis.por_grupo(K["6.4"], BG, A, "clasificacion")
    if not vacio(g, "Sin municipalidades que otorgaran licencias de edificación en esta selección."):
        g = g.dropna(subset=["valor"])
        ref = kpis.valor_total(K["6.4"], BG, A)["valor"]
        fig = c.columnas(g["grupo"].map(c.corto), g["valor"], [c.fmt(v, "porcentaje", 0) for v in g["valor"]],
                         "%{x}: %{y:.1f} %<br>%{customdata[0]:,.0f} obras verificadas de %{customdata[1]:,.0f} licencias<extra></extra>",
                         customdata=np.stack([g["numerador"], g["denominador"]], axis=1),
                         colores=[c.AZUL if elegida in (None, x) else c.CLARO for x in g["grupo"]],
                         ref=ref, ref_texto=f"<b>{c.fmt(ref, 'porcentaje')}</b><br>{ambito}<br>(todas)")
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

# ── Verificación con Gold ───────────────────────────────────────────────────
if f["sin_filtro"]:
    fk = c.fact_kpi()
    ref = fk[fk["es_total"] & (fk["anio"] == A)].set_index("id_kpi")["valor"]
    vivos = {"6.0": pt, "6.1": ca["valor"], "6.3": sr["valor"]}
    ok = all(np.isclose(v, ref[i], rtol=1e-9) for i, v in vivos.items())
    st.caption(("✔ Las tarjetas coinciden con fact_kpi (Gold)." if ok else "✖ Las tarjetas NO coinciden con fact_kpi: revisar.")
               + " Con filtros, los KPIs se calculan en vivo con las mismas fórmulas (data/gold/kpis.yaml).")
else:
    st.caption("Con filtros, los KPIs se calculan en vivo con las fórmulas de data/gold/kpis.yaml.")

"""Dashboard 5 — Servicios municipales y arbitrios (KPIs 5.0 a 5.4)."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import comun as c
from src import kpis

ANIOS = list(range(2020, 2026))

c.cabecera("Dashboard 5 · Servicios municipales y arbitrios",
           "¿Qué servicios prestan las municipalidades, cuántas cobran por ellos y prestan más las que tienen más recursos?")
f = c.filtros(ANIOS, 2025, "d5")
B = c.base().filtrar(f["ubigeos"])
BG = c.base().filtrar(f["ubigeos_geo"])   # solo ubicación: para comparar clasificaciones
A = f["anio"]
K = {i: c.kpi(i) for i in ["5.0", "5.0a", "5.0b", "5.1a", "5.1b", "5.2a", "5.2b", "5.2c", "5.3", "5.4"]}
elegida = None if f["clasificacion"] == "Todas" else f["clasificacion"]
ambito = "Perú" if f["departamento"] == "Todos" else "Selección"

if B.B.empty:
    st.warning("No hay municipalidades con esos filtros.")
    st.stop()


def vacio(g, texto="Sin datos para esta selección.") -> bool:
    if g is None or g.empty or g["valor"].isna().all():
        st.info(texto)
        return True
    return False


def previo(v_ant, unidad):
    return f"{A - 1}: {c.fmt(v_ant, unidad)}" if not pd.isna(v_ant) else "sin año anterior"


def sube(v, v_ant):
    return None if pd.isna(v) or pd.isna(v_ant) else bool(v >= v_ant)


# ── Tarjetas ────────────────────────────────────────────────────────────────
ar, li, se = (kpis.valor_total(K[i], B, A)["valor"] for i in ("5.0", "5.0a", "5.0b"))
ar_ant = kpis.valor_total(K["5.0"], B, A - 1, B.ult_mes[A])["valor"] if A - 1 in B.ult_mes else np.nan
cl, cl_ant = kpis.valor_total(K["5.1b"], B, A), kpis.valor_total(K["5.1b"], B, A - 1) if A > ANIOS[0] else {"valor": np.nan}
to, to_ant = kpis.valor_total(K["5.4"], B, A), kpis.valor_total(K["5.4"], B, A - 1) if A > ANIOS[0] else {"valor": np.nan}

t = st.columns(3)
with t[0]:
    var = (ar / ar_ant - 1) * 100 if ar_ant else np.nan
    sub = f"{'▲' if var >= 0 else '▼'} {c.num(abs(var), 1)} % frente a {A - 1}" if not pd.isna(var) else "sin año anterior"
    if ar > 0:
        p_l = 100 * li / ar
        sub += (f'<div style="display:flex;height:10px;border-radius:5px;overflow:hidden;margin:6px 0 4px 0">'
                f'<div style="width:{p_l:.1f}%;background:{c.AZUL}"></div><div style="width:{100 - p_l:.1f}%;background:{c.NARANJA}"></div></div>'
                f'<span style="color:{c.AZUL}">■</span> limpieza {c.fmt(li, "soles")} · '
                f'<span style="color:{c.NARANJA}">■</span> serenazgo {c.fmt(se, "soles")}')
    c.tarjeta("Arbitrios recaudados", c.fmt(ar, "soles"), sub)
with t[1]:
    c.tarjeta("Cobran arbitrio de limpieza", c.fmt(cl["valor"], "porcentaje"),
              f"de las {c.num(cl['denominador'])} que recogen residuos · {previo(cl_ant['valor'], 'porcentaje')}"
              if cl["denominador"] else "Ninguna recoge residuos según el RENAMU.",
              meta=sube(cl["valor"], cl_ant["valor"]), meta_texto=f"no bajar frente a {A - 1}")
with t[2]:
    c.tarjeta("Arbitrio de limpieza por tonelada recogida", c.fmt(to["valor"], "soles") if not pd.isna(to["valor"]) else "—",
              f"mediana de {c.num(to['n_municipalidades'])} municipalidades · {previo(to_ant['valor'], 'soles')}",
              meta=sube(to["valor"], to_ant["valor"]), meta_texto=f"no bajar frente a {A - 1}")
st.markdown(f'<span class="nota">{f["texto"]} · Arbitrios: SIAF. Servicios, serenos y residuos: RENAMU (declarados por cada '
            f'municipalidad).</span>', unsafe_allow_html=True)

# ── Fila 1 ──────────────────────────────────────────────────────────────────
g1, g2 = st.columns(2)

with g1, st.container(border=True):
    c.titulo_grafico(f"¿Cobran el servicio que prestan? Por clasificación, {A}",
                     "% de las que prestan el servicio que recaudan su arbitrio. Meta: no bajar frente al año anterior.")
    partes = {n: kpis.por_grupo(K[i], BG, A, "clasificacion").set_index("grupo") for i, n in [("5.1a", "Serenazgo"), ("5.1b", "Limpieza")]}
    tot = {n: kpis.valor_total(K[i], BG, A) for i, n in [("5.1a", "Serenazgo"), ("5.1b", "Limpieza")]}
    grupos = sorted(set().union(*[p.index for p in partes.values()]), key=lambda x: BG.orden["clasificacion"].get(x, 99))
    if not grupos:
        st.info("Sin datos para esta selección.")
    else:
        filas = [f"<b>{ambito}</b>"] + [c.corto(x) for x in grupos]
        z = [[tot[n]["valor"] for n in partes]] + [[partes[n]["valor"].get(x, np.nan) for n in partes] for x in grupos]
        nn = [[tot[n]["denominador"] for n in partes]] + [[partes[n]["denominador"].get(x, np.nan) for n in partes] for x in grupos]
        z, nn = np.array(z, dtype=float), np.array(nn, dtype=float)
        texto = [[("—" if np.isnan(v) else c.fmt(v, "porcentaje", 0)) for v in fila] for fila in z]
        fig = go.Figure(go.Heatmap(z=z, x=list(partes), y=filas, zmin=0, zmax=100, xgap=3, ygap=3,
                                   colorscale=[[0, "#eef5fd"], [0.5, c.SECUENCIAL[2]], [1, c.SECUENCIAL[6]]],
                                   text=texto, texttemplate="%{text}", textfont=dict(size=13), customdata=nn,
                                   hovertemplate="%{y} · %{x}: %{z:.1f} %<br>de %{customdata:.0f} que prestan el servicio<extra></extra>",
                                   colorbar=dict(thickness=10, outlinewidth=0, ticksuffix=" %", len=0.8)))
        c.estilo(fig, alto=360)
        fig.update_yaxes(autorange="reversed", tickfont=dict(size=12, color=c.TEXTO), showgrid=False)
        fig.update_xaxes(side="top", tickfont=dict(size=13, color=c.TEXTO))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with g2, st.container(border=True):
    c.titulo_grafico(f"Servicios según autonomía fiscal, {A} (% de municipalidades)",
                     "Q1 = 20 % que menos genera por sí mismo; Q5 = 20 % que más. Meta: que la distancia Q1–Q5 se reduzca.")
    fig = go.Figure()
    hay = False
    for i, n, color in [("5.2c", "Oficina ambiental", c.AGUA), ("5.2a", "Serenazgo", c.AZUL), ("5.2b", "Relleno sanitario", c.NARANJA)]:
        g = kpis.por_grupo(K[i], B, A, "quintil_autonomia")
        g = g[g["grupo"].isin(["Q1", "Q2", "Q3", "Q4", "Q5"])]
        if g.empty:
            continue
        hay = True
        fig.add_trace(go.Scatter(x=g["grupo"], y=g["valor"], name=n, mode="lines+markers", line=dict(color=color, width=2.5),
                                 marker=dict(size=9, line=dict(color="white", width=2)), customdata=np.stack([g["numerador"], g["denominador"]], axis=1),
                                 hovertemplate=f"{n} · %{{x}}: %{{y:.0f}} %<br>%{{customdata[0]:.0f}} de %{{customdata[1]:.0f}}<extra></extra>"))
        fig.add_annotation(x=g["grupo"].iloc[-1], y=g["valor"].iloc[-1], text=c.fmt(g["valor"].iloc[-1], "porcentaje", 0),
                           showarrow=False, xanchor="left", xshift=10, font=dict(color=c.TEXTO, size=12))
        fig.add_annotation(x=g["grupo"].iloc[0], y=g["valor"].iloc[0], text=c.fmt(g["valor"].iloc[0], "porcentaje", 0),
                           showarrow=False, xanchor="right", xshift=-10, font=dict(color=c.TEXTO, size=12))
    if not hay:
        st.info("Sin datos para esta selección.")
    else:
        c.estilo(fig, alto=360, eje_pct=True, leyenda=True)
        fig.update_layout(margin=dict(t=40, l=40, r=40))
        fig.update_yaxes(range=[0, 105])
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

# ── Fila 2 ──────────────────────────────────────────────────────────────────
g3, g4 = st.columns(2)

with g3, st.container(border=True):
    c.titulo_grafico(f"Arbitrio de serenazgo por sereno, por clasificación, {A} (S/ al año)",
                     "Arbitrio de serenazgo ÷ serenos de la municipalidad típica (mediana). Meta: no bajar frente al año anterior.")
    g = kpis.por_grupo(K["5.3"], BG, A, "clasificacion")
    if not vacio(g, "Sin municipalidades con serenos que cobren arbitrio de serenazgo en esta selección."):
        g = g.dropna(subset=["valor"]).iloc[::-1]
        ref = kpis.valor_total(K["5.3"], BG, A)["valor"]
        y = g["grupo"].map(c.corto)
        col = [c.AZUL if elegida in (None, x) else c.CLARO for x in g["grupo"]]
        fig = go.Figure()
        for yy, v, cc in zip(y, g["valor"], col):          # piruleta: tallo + punto
            fig.add_trace(go.Scatter(x=[0, v], y=[yy, yy], mode="lines", line=dict(color=cc, width=3), hoverinfo="skip", showlegend=False))
        fig.add_trace(go.Scatter(x=g["valor"], y=y, mode="markers+text", marker=dict(size=14, color=col, line=dict(color="white", width=2)),
                                 text=[f"S/ {c.num(v)}" for v in g["valor"]], textposition="middle right", textfont=dict(color=c.TEXTO),
                                 customdata=g["n_municipalidades"], showlegend=False,
                                 hovertemplate="%{y}: S/ %{x:,.0f} por sereno<br>%{customdata} municipalidades<extra></extra>"))
        if not pd.isna(ref):
            fig.add_vline(x=ref, line=dict(color=c.TEXTO, width=1.5, dash="dash"),
                          annotation_text=f"<b>S/ {c.num(ref)}</b> mediana {'del Perú' if ambito == 'Perú' else 'selección'}",
                          annotation_position="top right", annotation_font=dict(color=c.TEXTO, size=11))
        c.estilo(fig, alto=340)
        fig.update_xaxes(range=[0, g["valor"].max() * 1.3], showgrid=True, gridcolor=c.REJILLA, tickprefix="S/ ")
        fig.update_yaxes(tickfont=dict(size=12, color=c.TEXTO), showgrid=False)
        fig.update_layout(margin=dict(t=30))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with g4, st.container(border=True):
    c.titulo_grafico(f"Arbitrio de limpieza por tonelada recogida, por clasificación, {A} (S/)",
                     "Arbitrio de limpieza ÷ toneladas recogidas al año, municipalidad típica (mediana). Meta: no bajar.")
    g = kpis.por_grupo(K["5.4"], BG, A, "clasificacion")
    if not vacio(g, "Sin municipalidades que recojan residuos y cobren arbitrio de limpieza en esta selección."):
        g = g.dropna(subset=["valor"])
        ref = kpis.valor_total(K["5.4"], BG, A)["valor"]
        fig = c.columnas(g["grupo"].map(c.corto), g["valor"], [f"S/ {c.num(v)}" for v in g["valor"]],
                         "%{x}: S/ %{y:,.1f} por tonelada<br>%{customdata} municipalidades<extra></extra>",
                         customdata=g["n_municipalidades"], eje_pct=False,
                         colores=[c.AZUL if elegida in (None, x) else c.CLARO for x in g["grupo"]],
                         ref=ref, ref_texto=f"<b>S/ {c.num(ref)}</b><br>Mediana<br>{'del Perú' if ambito == 'Perú' else 'selección'}")
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

# ── Verificación con Gold ───────────────────────────────────────────────────
if f["sin_filtro"]:
    fk = c.fact_kpi()
    ref = fk[fk["es_total"] & (fk["anio"] == A)].set_index("id_kpi")["valor"]
    vivos = {"5.0": ar, "5.1b": cl["valor"], "5.4": to["valor"]}
    ok = all(np.isclose(v, ref[i], rtol=1e-9) for i, v in vivos.items())
    st.caption(("✔ Las tarjetas coinciden con fact_kpi (Gold)." if ok else "✖ Las tarjetas NO coinciden con fact_kpi: revisar.")
               + " Con filtros, los KPIs se calculan en vivo con las mismas fórmulas (data/gold/kpis.yaml).")
else:
    st.caption("Con filtros, los KPIs se calculan en vivo con las fórmulas de data/gold/kpis.yaml.")

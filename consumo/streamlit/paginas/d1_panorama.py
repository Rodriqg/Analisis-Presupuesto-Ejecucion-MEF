"""Dashboard 1 — Panorama financiero y dependencia (KPIs 1.0 a 1.5)."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import comun as c
from src import kpis

ANIOS = list(range(2020, 2026))

c.cabecera("Dashboard 1 · Panorama financiero y dependencia",
           "¿Cuánto dinero tienen las municipalidades, de dónde viene y cuánto generan ellas mismas?")
f = c.filtros(ANIOS, 2025, "d1")
B = c.base().filtrar(f["ubigeos"])
A = f["anio"]
K = {i: c.kpi(i) for i in ["1.0", "1.1", "1.2", "1.3", "1.4", "1.5"]}

if B.B.empty:
    st.warning("No hay municipalidades con esos filtros.")
    st.stop()

# ── Tarjetas ────────────────────────────────────────────────────────────────
ing = kpis.valor_total(K["1.0"], B, A)
ing_ant = kpis.valor_total(K["1.0"], B, A - 1, B.ult_mes[A]) if A - 1 in B.ult_mes else {"valor": np.nan}
aut, aut_ant = kpis.valor_total(K["1.1"], B, A), kpis.valor_total(K["1.1"], B, A - 1)
cob, cob_ant = kpis.valor_total(K["1.2"], B, A), kpis.valor_total(K["1.2"], B, A - 1)

t = st.columns(3)
with t[0]:
    var = (ing["valor"] / ing_ant["valor"] - 1) * 100 if ing_ant["valor"] else np.nan
    flecha = "" if pd.isna(var) else ("▲" if var >= 0 else "▼")
    c.tarjeta("Ingreso del año", c.fmt(ing["valor"], "soles"),
              f"{flecha} {c.num(abs(var), 1)} % frente a {A - 1}" if not pd.isna(var) else "sin año anterior")
with t[1]:
    c.tarjeta("Autonomía fiscal", c.fmt(aut["valor"], "porcentaje"),
              f"{A - 1}: {c.fmt(aut_ant['valor'], 'porcentaje')}" if not pd.isna(aut_ant["valor"]) else "sin año anterior",
              meta=None if pd.isna(aut_ant["valor"]) else bool(aut["valor"] >= aut_ant["valor"]),
              meta_texto=f"no bajar frente a {A - 1}")
with t[2]:
    c.tarjeta("Cobertura del gasto corriente", c.fmt(cob["valor"], "porcentaje"),
              f"{A - 1}: {c.fmt(cob_ant['valor'], 'porcentaje')}" if not pd.isna(cob_ant["valor"]) else "sin año anterior",
              meta=None if pd.isna(cob_ant["valor"]) else bool(cob["valor"] >= cob_ant["valor"]),
              meta_texto=f"subir frente a {A - 1}; a largo plazo, 100 %")
st.markdown(f'<span class="nota">{f["texto"]} · {c.num(ing["n_municipalidades"])} municipalidades con SIAF en {A}. '
            f'Ingreso del año = recaudado sin saldos de balance ni endeudamiento.</span>', unsafe_allow_html=True)

# ── Fila 1 de gráficos ───────────────────────────────────────────────────────
g1, g2 = st.columns(2)

with g1, st.container(border=True):
    c.titulo_grafico("Evolución financiera 2020–2025", f"Ámbito: {f['texto']}. No le afecta el filtro de año.")
    serie = pd.DataFrame([{"anio": a, **{i: kpis.valor_total(K[i], B, a)["valor"] for i in ["1.1", "1.2", "1.3"]}} for a in ANIOS])
    fig = go.Figure()
    for i, color, nombre in [("1.1", c.AZUL, "Autonomía fiscal"), ("1.2", c.NARANJA, "Cobertura del gasto corriente"),
                             ("1.3", c.AGUA, "Dependencia del canon")]:
        fig.add_trace(go.Scatter(x=serie["anio"], y=serie[i], name=nombre, mode="lines+markers",
                                 line=dict(color=color, width=2), marker=dict(size=8, line=dict(color="white", width=2)),
                                 hovertemplate=f"{nombre}<br>%{{x}}: %{{y:.1f}} %<extra></extra>"))
        ult = serie[i].iloc[-1]
        if not pd.isna(ult):
            fig.add_annotation(x=ANIOS[-1], y=ult, text=c.fmt(ult, "porcentaje"), showarrow=False, xanchor="left",
                               xshift=10, font=dict(color=c.TEXTO, size=12))
    fig.add_vline(x=A, line=dict(color="#bdbdbd", width=1, dash="dot"))
    c.estilo(fig, eje_pct=True, leyenda=True)
    fig.update_layout(hovermode="x unified", margin=dict(r=60, t=50))
    fig.update_xaxes(tickmode="array", tickvals=ANIOS)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with g2, st.container(border=True):
    vista = st.radio("Comparar por", ["Autonomía · clasificación", "Cobertura · personal", "Canon · meta del predial"],
                     horizontal=True, key="d1_vista", label_visibility="collapsed")
    if vista.startswith("Autonomía"):
        id_, corte, titulo = "1.1", "clasificacion", f"Autonomía fiscal por clasificación, {A}"
        nota = "Σ ingresos propios ÷ Σ ingreso del año, todas juntas. Meta: no bajar frente al año anterior."
    elif vista.startswith("Cobertura"):
        tipo = st.radio("Personal", ["Planilla", "Planilla + locación"], horizontal=True, key="d1_planilla")
        id_, corte = "1.2", "tramo_planilla" if tipo == "Planilla" else "tramo_planilla_locacion"
        titulo = f"Cobertura del gasto corriente por tamaño del personal ({tipo.lower()}), {A}"
        nota = "Ingresos propios ÷ gasto corriente de la municipalidad típica (mediana). Meta: 100 % a largo plazo."
    else:
        id_, corte, titulo = "1.3", "meta_predial", f"Dependencia del canon según meta del predial, {A}"
        nota = "Σ canon ÷ Σ ingreso del año, todas juntas. Meta: que baje frente al año anterior."
    B2 = c.base().filtrar(f["ubigeos_geo"]) if corte == "clasificacion" else B   # comparar clasificaciones: solo la ubicación filtra
    g = kpis.por_grupo(K[id_], B2, A, corte)
    g = g[g["grupo"] != "Sin dato"]
    elegida = f["clasificacion"] if corte == "clasificacion" and f["clasificacion"] != "Todas" else None
    etiqueta = g["grupo"].replace({"Sin clasificación": "Sin clas.", "Sí": "Con meta", "No": "Sin meta"})
    c.titulo_grafico(titulo, nota)
    color_barras = [c.AZUL if elegida in (None, x) else "#b6d5f8" for x in g["grupo"]]
    fig = go.Figure(go.Bar(x=etiqueta, y=g["valor"], marker=dict(color=color_barras, cornerradius=4),
                           text=[c.fmt(v, "porcentaje", 0) for v in g["valor"]], textposition="outside",
                           textfont=dict(color=c.TEXTO), cliponaxis=False,
                           customdata=g["n_municipalidades"],
                           hovertemplate="%{x}: %{y:.1f} %<br>%{customdata} municipalidades<extra></extra>"))
    # Línea de referencia: el mismo cálculo que las barras, para todas las municipalidades de la selección
    ambito = "Perú" if (f["sin_filtro"] or (corte == "clasificacion" and f["departamento"] == "Todos")) else "Selección"
    if K[id_].get("grupos") == "mediana":
        ref = kpis.agregar(kpis.universo(K[id_], B2, A), K[id_], "mediana")["valor"]
        etiqueta_ref = f"Mediana<br>{ambito.lower() if ambito != 'Perú' else 'del Perú'}"
    else:
        ref = kpis.valor_total(K[id_], B2, A)["valor"]
        etiqueta_ref = "Perú<br>(todas)" if ambito == "Perú" else "Selección<br>(todas)"
    if not pd.isna(ref):
        fig.add_hline(y=ref, line=dict(color=c.TEXTO, width=1.5, dash="dash"))
        # La etiqueta va fuera del área de barras (margen derecho), para no chocar con los valores
        fig.add_annotation(xref="paper", x=1, y=ref, xanchor="left", xshift=6, showarrow=False, align="left",
                           text=f"<b>{c.fmt(ref, 'porcentaje')}</b><br>{etiqueta_ref}", font=dict(color=c.TEXTO, size=11))
    c.estilo(fig, alto=300 if id_ == "1.2" else 330, eje_pct=True)
    fig.update_layout(margin=dict(r=80))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

# ── Fila 2 de gráficos ───────────────────────────────────────────────────────
g3, g4 = st.columns(2)

with g3, st.container(border=True):
    if f["provincia"] != "Todas":
        # Detalle: cada municipalidad de la provincia frente a la mediana nacional de su clasificación (lo que cuenta el 1.4)
        dm = c.municipalidades()
        en_prov = dm[(dm["departamento"] == f["departamento"]) & (dm["provincia"] == f["provincia"])]
        if f["clasificacion"] != "Todas":
            en_prov = en_prov[en_prov["clasificacion"] == f["clasificacion"]]
        todo = c.base().B
        todo = todo[todo["anio"] == A]
        mediana = todo.groupby("clasificacion")["autonomia"].median()
        d = (todo[todo["ubigeo"].isin(en_prov["ubigeo"])].dropna(subset=["autonomia"])
             .merge(dm[["ubigeo", "distrito"]], on="ubigeo", suffixes=("_b", "")))
        d["mediana"] = d["clasificacion"].map(mediana)
        d["nombre"] = [f"{x.title()} (provincial)" if t == "Provincial" else x.title() for x, t in zip(d["distrito"], d["tipo_municipalidad"])]
        d = d.sort_values("autonomia")
        arriba = int((d["autonomia"] > d["mediana"]).sum())
        c.titulo_grafico(f"Autonomía de cada municipalidad frente a la típica de su clasificación, provincia de {f['provincia'].title()}, {A}",
                         f"Marca negra = mediana nacional de su clasificación. Azul: por encima; rojo: por debajo. "
                         f"Por encima: {arriba} de {len(d)}.")
        if d.empty:
            st.info("Sin datos de autonomía para esa selección.")
        else:
            sel = f["distrito"].title() if f["distrito"] != "Todos" else None
            colores = [c.AZUL if a > m else c.ROJO for a, m in zip(d["autonomia"], d["mediana"])]
            fig = go.Figure()
            fig.add_trace(go.Bar(y=d["nombre"], x=100 * d["autonomia"], orientation="h", name="Autonomía fiscal",
                                 marker=dict(color=colores, cornerradius=3,
                                             line=dict(color=[c.TEXTO if sel and n.startswith(sel) else "rgba(0,0,0,0)" for n in d["nombre"]], width=2)),
                                 customdata=np.stack([d["clasificacion"], 100 * d["mediana"]], axis=1),
                                 hovertemplate="%{y} · clasificación %{customdata[0]}<br>Autonomía: %{x:.1f} %"
                                               "<br>Mediana de su clasificación: %{customdata[1]:.1f} %<extra></extra>"))
            fig.add_trace(go.Scatter(y=d["nombre"], x=100 * d["mediana"], mode="markers", name="Mediana de su clasificación",
                                     marker=dict(symbol="line-ns", size=22, color=c.TEXTO, line=dict(width=3, color=c.TEXTO)),
                                     hoverinfo="skip"))
            # Valor a la derecha de lo que llegue más lejos (barra o marca), para que no se tapen
            fig.add_trace(go.Scatter(y=d["nombre"], x=100 * np.fmax(d["autonomia"], d["mediana"]), mode="text",
                                     text=["\u2002" + c.fmt(100 * v, "porcentaje", 1) for v in d["autonomia"]], textposition="middle right",
                                     textfont=dict(color=c.TEXTO, size=11), hoverinfo="skip", cliponaxis=False))
            c.estilo(fig, alto=max(240, 30 * len(d) + 50))
            fig.update_xaxes(showgrid=True, gridcolor=c.REJILLA, ticksuffix=" %", range=[0, max(100 * d["autonomia"].max(), 100 * d["mediana"].max()) * 1.18])
            fig.update_yaxes(tickfont=dict(size=12, color=c.TEXTO), showgrid=False)
            fig.update_layout(bargap=0.3, showlegend=False, margin=dict(r=40))
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    else:
        por_prov = f["departamento"] != "Todos"
        corte = "provincia" if por_prov else "departamento"
        g = kpis.por_grupo(K["1.4"], B, A, corte).dropna(subset=["valor"])
        nombre = g["grupo"].map(c.nombre_depto if not por_prov else str.title)
        c.titulo_grafico(f"Municipalidades con más autonomía que la típica de su grupo, por {corte}, {A}",
                         "% de municipalidades sobre la mediana nacional de su clasificación; 50 % = como sus pares. Meta: 50 % o más."
                         + (" Elige una provincia para ver cada municipalidad." if por_prov else ""))
        cm, cr = st.columns([1, 1]) if not por_prov else (None, st.container())
        if not por_prov:
            with cm:
                mapa = go.Figure(go.Choropleth(geojson=c.geo_departamentos(), featureidkey="properties.departamento",
                                               locations=g["grupo"], z=g["valor"], zmin=0, zmax=100,
                                               colorscale=c.DIVERGENTE, zmid=50,
                                               marker_line_color="white", marker_line_width=1,
                                               customdata=np.stack([nombre, g["n_municipalidades"]], axis=1),
                                               hovertemplate="%{customdata[0]}: %{z:.0f} %<br>%{customdata[1]} municipalidades<extra></extra>",
                                               colorbar=dict(orientation="h", y=-0.02, yanchor="top", len=0.9, thickness=10, outlinewidth=0,
                                                             tickvals=[0, 50, 100], ticktext=["0 %", "50 %", "100 %"])))
                mapa.update_geos(visible=False, projection_type="mercator", lonaxis_range=[-81.6, -68.4], lataxis_range=[-18.6, 0.2])
                c.estilo(mapa, alto=420)
                st.plotly_chart(mapa, width="stretch", config={"displayModeBar": False})
        with cr:
            r = g.assign(nombre=nombre).sort_values("valor")
            colores = [c.AZUL if v >= 50 else c.ROJO for v in r["valor"]]
            fig = go.Figure(go.Bar(y=r["nombre"], x=r["valor"], orientation="h", marker=dict(color=colores, cornerradius=3),
                                   text=[c.fmt(v, "porcentaje", 0) for v in r["valor"]], textposition="outside",
                                   textfont=dict(color=c.TEXTO, size=11), cliponaxis=False, customdata=r["n_municipalidades"],
                                   hovertemplate="%{y}: %{x:.0f} %<br>%{customdata} municipalidades<extra></extra>"))
            fig.add_vline(x=50, line=dict(color=c.TEXTO_2, width=1, dash="dot"), layer="below",
                          annotation_text="50 %", annotation_position="bottom", annotation_font=dict(color=c.TEXTO_2, size=11))
            c.estilo(fig, alto=max(260, 17 * len(r) + 40))
            fig.update_xaxes(range=[0, 105], showticklabels=False)
            fig.update_yaxes(tickfont=dict(size=11, color=c.TEXTO))
            fig.update_layout(bargap=0.25, margin=dict(b=24))
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with g4, st.container(border=True):
    c.titulo_grafico("Canon no arrastrado al año siguiente (% del canon disponible)",
                     f"Ámbito: {f['texto']}. 1 − saldo que pasa al año siguiente ÷ canon disponible. 2025 usa el saldo parcial de 2026.")
    s = pd.DataFrame([{"anio": a, **kpis.valor_total(K["1.5"], B, a)} for a in ANIOS])
    fig = go.Figure(go.Bar(x=s["anio"], y=s["valor"],
                           marker=dict(color=[c.AZUL if a == A else "#84b9f3" for a in s["anio"]], cornerradius=4),
                           text=[c.fmt(v, "porcentaje") for v in s["valor"]], textposition="outside",
                           textfont=dict(color=c.TEXTO), cliponaxis=False,
                           customdata=np.stack([s["denominador"] / 1e6, s["n_municipalidades"]], axis=1),
                           hovertemplate="%{x}: %{y:.1f} %<br>Canon disponible: S/ %{customdata[0]:,.0f} M"
                                         "<br>%{customdata[1]} municipalidades con canon<extra></extra>"))
    c.estilo(fig, alto=420, eje_pct=True)
    fig.update_xaxes(tickmode="array", tickvals=ANIOS)
    fig.update_yaxes(range=[0, 100])
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

# ── Verificación con Gold ───────────────────────────────────────────────────
if f["sin_filtro"]:
    fk = c.fact_kpi()
    ref = fk[fk["es_total"] & (fk["anio"] == A)].set_index("id_kpi")["valor"]
    vivos = {"1.0": ing["valor"], "1.1": aut["valor"], "1.2": cob["valor"]}
    ok = all(np.isclose(v, ref[i], rtol=1e-9) for i, v in vivos.items())
    st.caption(("✔ Las tarjetas coinciden con fact_kpi (Gold)." if ok else "✖ Las tarjetas NO coinciden con fact_kpi: revisar.")
               + " Con filtros, los KPIs se calculan en vivo con las mismas fórmulas (data/gold/kpis.yaml).")
else:
    st.caption("Con filtros, los KPIs se calculan en vivo con las fórmulas de data/gold/kpis.yaml. "
               "El 1.4 compara contra la mediana nacional de cada clasificación.")

"""Dashboard 4 — Cobranza y morosidad del predial (KPIs 4.0 a 4.4)."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import comun as c
from src import kpis

ANIOS = list(range(2020, 2026))

c.cabecera("Dashboard 4 · Cobranza y morosidad del predial",
           "¿Qué tan grande es la deuda del predial, cuánto se logra cobrar y qué brechas hay en su recuperación?")
f = c.filtros(ANIOS, 2025, "d4")
B = c.base().filtrar(f["ubigeos"])
BG = c.base().filtrar(f["ubigeos_geo"])   # solo ubicación: para comparar clasificaciones
A = f["anio"]
K = {i: c.kpi(i) for i in ["4.0", "4.1", "4.2", "4.3", "4.4"]}
elegida = None if f["clasificacion"] == "Todas" else f["clasificacion"]
ambito = "Perú" if f["sin_filtro"] else "Selección"

if B.B.empty:
    st.warning("No hay municipalidades con esos filtros.")
    st.stop()


def ant(id_):
    return kpis.valor_total(K[id_], B, A - 1) if A - 1 in ANIOS else {"valor": np.nan}


def previo(v_ant, unidad):
    return f"{A - 1}: {c.fmt(v_ant, unidad)}" if not pd.isna(v_ant) else "sin año anterior"


def vacio(g, texto="Sin datos para esta selección.") -> bool:
    if g is None or g.empty or g["valor"].isna().all():
        st.info(texto)
        return True
    return False


# ── Tarjetas ────────────────────────────────────────────────────────────────
de = kpis.universo(K["4.0"], B, A)
deuda, ordi, coac = de["saldo_total"].sum(), de["saldo_ordinario"].sum(), de["saldo_coactivo"].sum()
de_ant = kpis.valor_total(K["4.0"], B, A - 1)["valor"] if A - 1 in ANIOS else np.nan
co, co_ant = kpis.valor_total(K["4.1"], B, A), ant("4.1")
me, me_ant = kpis.valor_total(K["4.3"], B, A), ant("4.3")

t = st.columns(3)
with t[0]:
    if len(de) and deuda > 0:
        p_o = 100 * ordi / deuda
        barra = (f'<div style="display:flex;height:10px;border-radius:5px;overflow:hidden;margin:6px 0 4px 0">'
                 f'<div style="width:{p_o:.1f}%;background:{c.AZUL}"></div><div style="width:{100 - p_o:.1f}%;background:{c.NARANJA}"></div></div>'
                 f'<span style="color:{c.AZUL}">■</span> ordinaria {c.num(p_o)} % · '
                 f'<span style="color:{c.NARANJA}">■</span> coactiva {c.num(100 - p_o)} %')
        c.tarjeta("Deuda del predial por cobrar", c.fmt(deuda, "soles"),
                  f"{c.num(len(de))} municipalidades que informan su saldo · {previo(de_ant, 'soles')}" + barra)
    else:
        c.tarjeta("Deuda del predial por cobrar", "—", "Sin saldo informado en el ESAT.")
with t[1]:
    c.tarjeta("Cobranza respecto a la emisión del año", c.fmt(co["valor"], "porcentaje"),
              f"cobrado ÷ emitido del predial del año · {previo(co_ant['valor'], 'porcentaje')}",
              meta=None if pd.isna(co["valor"]) or pd.isna(co_ant["valor"]) else bool(co["valor"] >= co_ant["valor"]),
              meta_texto=f"no bajar frente a {A - 1}; a largo plazo, cerca de 100 %")
with t[2]:
    c.tarjeta("Deuda pendiente", f"{c.fmt(me['valor'], 'meses')} meses" if not pd.isna(me["valor"]) else "—",
              f"de recaudación del predial (mediana) · {previo(me_ant['valor'], 'meses')}",
              meta=None if pd.isna(me["valor"]) or pd.isna(me_ant["valor"]) else bool(me["valor"] <= me_ant["valor"]),
              meta_texto=f"no subir frente a {A - 1}")
st.markdown(f'<span class="nota">{f["texto"]} · Cobranza, emisión y deuda: ESAT (SISMEPRE). Los KPIs de cobranza usan solo '
            f'municipalidades con los 12 meses informados y sin valores atípicos.</span>', unsafe_allow_html=True)

# ── Fila 1 ──────────────────────────────────────────────────────────────────
g1, g2 = st.columns(2)

with g1, st.container(border=True):
    c.titulo_grafico(f"Cobranza respecto a la emisión del año, por clasificación, {A}",
                     "Σ cobrado ÷ Σ emitido. Pista gris = meta de largo plazo (100 %); marca = año anterior.")
    g = kpis.por_grupo(K["4.1"], BG, A, "clasificacion")
    if not vacio(g):
        g = g.dropna(subset=["valor"]).iloc[::-1]
        g_ant = kpis.por_grupo(K["4.1"], BG, A - 1, "clasificacion").set_index("grupo")["valor"] if A - 1 in ANIOS else pd.Series(dtype=float)
        y = g["grupo"].map(c.corto)
        fig = go.Figure()
        fig.add_trace(go.Bar(y=y, x=[100] * len(g), orientation="h", marker=dict(color="#ececec", cornerradius=4),
                             hoverinfo="skip", showlegend=False, width=0.62))
        fig.add_trace(go.Bar(y=y, x=g["valor"], orientation="h", name=str(A), width=0.62,
                             marker=dict(color=[c.AZUL if elegida in (None, x) else c.CLARO for x in g["grupo"]], cornerradius=4),
                             customdata=g["n_municipalidades"],
                             hovertemplate="%{y}: %{x:.1f} %<br>%{customdata} municipalidades<extra></extra>"))
        va = g["grupo"].map(g_ant)
        fig.add_trace(go.Scatter(y=y, x=va, mode="markers", name=str(A - 1),
                                 marker=dict(symbol="line-ns", size=24, color=c.TEXTO, line=dict(width=3, color=c.TEXTO)),
                                 hovertemplate=f"%{{y}} · {A - 1}: %{{x:.1f}} %<extra></extra>"))
        # Valor a la derecha de la pista (fuera de la barra, para que la marca del año anterior no lo tape)
        fig.add_trace(go.Scatter(y=y, x=[102] * len(g), mode="text", text=[f"<b>{c.fmt(v, 'porcentaje', 0)}</b>" for v in g["valor"]],
                                 textposition="middle right", textfont=dict(color=c.TEXTO, size=12), hoverinfo="skip", showlegend=False))
        c.estilo(fig, alto=340, leyenda=True)
        fig.update_layout(barmode="overlay", margin=dict(t=36))
        fig.update_xaxes(range=[0, 116], ticksuffix=" %", showgrid=True, gridcolor=c.REJILLA, tickvals=[0, 20, 40, 60, 80, 100])
        fig.update_yaxes(tickfont=dict(size=12, color=c.TEXTO), showgrid=False)
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with g2, st.container(border=True):
    c.titulo_grafico(f"Recuperación de la deuda atrasada, con y sin área coactiva, {A}",
                     "Σ cobrado de años anteriores ÷ Σ deuda al cierre del año anterior. Meta: no bajar frente al año anterior.")
    if A == ANIOS[0]:
        st.info(f"Sin datos en {A}: necesita la deuda del año anterior (empieza en 2021).")
    else:
        d = kpis.universo(K["4.2"], BG, A)
        d = d[d["area_coactiva_grupo"] != "Sin dato"]
        filas = [{"grupo": "Todas", "area": a, **kpis.agregar(x, K["4.2"], "ratio")} for a, x in d.groupby("area_coactiva_grupo")]
        filas += [{"grupo": cl, "area": a, **kpis.agregar(x, K["4.2"], "ratio")} for (cl, a), x in d.groupby(["clasificacion", "area_coactiva_grupo"])]
        g = pd.DataFrame(filas)
        if not vacio(g):
            ancho = g.pivot(index="grupo", columns="area", values="valor")
            n = g.pivot(index="grupo", columns="area", values="n_municipalidades")
            orden = ["Todas"] + sorted([x for x in ancho.index if x != "Todas"], key=lambda x: BG.orden["clasificacion"].get(x, 99))
            ancho, n = ancho.reindex(orden[::-1]), n.reindex(orden[::-1])
            y = [("<b>Todas</b>" if x == "Todas" else c.corto(x)) for x in ancho.index]
            fig = go.Figure()
            for i, (_, r) in enumerate(ancho.iterrows()):      # la línea de cada grupo une sus dos puntos
                fig.add_trace(go.Scatter(x=list(r.dropna().values), y=[y[i]] * int(r.notna().sum()), mode="lines",
                                         line=dict(color="#c9c9c9", width=3), hoverinfo="skip", showlegend=False))
            for col, color in [("Sin área coactiva", c.NARANJA), ("Con área coactiva", c.AZUL)]:
                if col in ancho:
                    fig.add_trace(go.Scatter(x=ancho[col], y=y, mode="markers", name=col,
                                             marker=dict(size=13, color=color, line=dict(color="white", width=2)),
                                             customdata=n[col] if col in n else None,
                                             hovertemplate=f"%{{y}} · {col.lower()}: %{{x:.1f}} %<br>%{{customdata}} municipalidades<extra></extra>"))
            c.estilo(fig, alto=340, leyenda=True)
            fig.update_layout(margin=dict(t=36))
            fig.update_xaxes(range=[0, 101], ticksuffix=" %", showgrid=True, gridcolor=c.REJILLA)
            fig.update_yaxes(tickfont=dict(size=12, color=c.TEXTO), showgrid=False)
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
            st.caption("Cada fila une los dos grupos de una clasificación; la distancia es la brecha. "
                       "Pasa el cursor para ver cuántas municipalidades hay en cada punto.")

# ── Fila 2 ──────────────────────────────────────────────────────────────────
g3, g4 = st.columns(2)

with g3, st.container(border=True):
    c.titulo_grafico("Deuda pendiente en meses de recaudación, 2020–2025",
                     f"Ámbito: {f['texto']}. Deuda ÷ predial del año × 12, municipalidad típica (mediana). Meta: que baje cada año.")
    s = pd.DataFrame([{"anio": a, **kpis.valor_total(K["4.3"], B, a)} for a in ANIOS]).dropna(subset=["valor"])
    if s.empty:
        st.info("Sin datos para esta selección.")
    else:
        sube = s["valor"].diff() > 0
        fig = go.Figure(go.Scatter(x=s["anio"], y=s["valor"], mode="lines+markers+text", line=dict(color=c.AZUL, width=2.5),
                                   marker=dict(size=[14 if a == A else 9 for a in s["anio"]],
                                               color=[c.ROJO if x else c.AZUL for x in sube], line=dict(color="white", width=2)),
                                   text=[c.fmt(v, "meses") for v in s["valor"]], textposition="top center",
                                   textfont=dict(color=c.TEXTO), customdata=s["n_municipalidades"],
                                   hovertemplate="%{x}: %{y:.1f} meses<br>%{customdata} municipalidades<extra></extra>"))
        c.estilo(fig, alto=330)
        fig.update_xaxes(tickmode="array", tickvals=ANIOS)
        fig.update_yaxes(ticksuffix=" m", range=[0, s["valor"].max() * 1.2])
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.caption("Punto rojo = subió frente al año anterior (no cumple la meta); el punto grande es el año elegido.")

with g4, st.container(border=True):
    c.titulo_grafico(f"Municipalidades que emiten valores de cobranza, por tamaño del equipo de rentas, {A}",
                     "% que emitió órdenes de pago o resoluciones (sin ellas no hay cobranza coactiva). Meta: no bajar.")
    if A < 2022:
        st.info(f"Sin datos en {A}: el cuestionario (SISMEPRE) existe desde 2022.")
    else:
        g = kpis.por_grupo(K["4.4"], B, A, "tramo_equipo_rentas")
        if not vacio(g, "Sin datos para esta selección (no respondió el cuestionario)."):
            g = g[g["grupo"].notna() & (g["grupo"] != "Sin dato")]
            tot = kpis.valor_total(K["4.4"], B, A)["valor"]
            fig = c.columnas([f"{x} personas" for x in g["grupo"]], g["valor"], [c.fmt(v, "porcentaje", 0) for v in g["valor"]],
                             "%{x}: %{y:.1f} %<br>%{customdata[0]:.0f} de %{customdata[1]:.0f} municipalidades<extra></extra>",
                             customdata=np.stack([g["numerador"], g["denominador"]], axis=1),
                             ref=tot, ref_texto=f"<b>{c.fmt(tot, 'porcentaje')}</b><br>{ambito}<br>(todas)")
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

# ── Verificación con Gold ───────────────────────────────────────────────────
if f["sin_filtro"]:
    fk = c.fact_kpi()
    ref = fk[fk["es_total"] & (fk["anio"] == A)].set_index("id_kpi")["valor"]
    vivos = {"4.0": deuda, "4.1": co["valor"], "4.3": me["valor"]}
    ok = all(np.isclose(v, ref[i], rtol=1e-9) for i, v in vivos.items())
    st.caption(("✔ Las tarjetas coinciden con fact_kpi (Gold)." if ok else "✖ Las tarjetas NO coinciden con fact_kpi: revisar.")
               + " Con filtros, los KPIs se calculan en vivo con las mismas fórmulas (data/gold/kpis.yaml).")
else:
    st.caption("Con filtros, los KPIs se calculan en vivo con las fórmulas de data/gold/kpis.yaml.")

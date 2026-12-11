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
K = {i: c.kpi(i) for i in ["A.1a", "A.1b", "A.1c", "A.2", "A.2b", "A.3", "A.4", "A.5"]}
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

# Todos los casos por revisar: la misma lista alimenta la tarjeta, el gráfico 3 y la tabla
CAT = c.catalogo()
casos = kpis.atipicos(B, CAT)
casos["excluido"] = casos["kpis"] != ""
at = casos[casos["anio"] == A]
n_excl = int(at["excluido"].sum())

t = st.columns(3)
with t[0]:
    n_meta = int(((B.B["anio"] == A) & (B.B["meta_predial"] == "Sí")).sum())
    c.tarjeta("Municipalidades en las tres fuentes", c.fmt(tres["valor"], "porcentaje"),
              f"{c.num(tres['numerador'])} de {c.num(tres['denominador'])}. SIAF y RENAMU cubren a todas; el SISMEPRE solo se exige "
              f"a las {c.num(n_meta)} de la meta del predial")
with t[1]:
    c.tarjeta("Concordancia del predial ESAT ÷ SIAF", c.fmt(con["valor"], "porcentaje"),
              f"{c.fmt(con['numerador'], 'soles')} frente a {c.fmt(con['denominador'], 'soles')} · "
              f"{c.num(dif['valor'])} difieren en más de 10 %" if con["n_municipalidades"] else "Sin municipalidades con el año completo en el ESAT.",
              meta=None if pd.isna(con["valor"]) else bool(95 <= con["valor"] <= 105), meta_texto="entre 95 % y 105 %")
with t[2]:
    c.tarjeta("Registros a revisar", c.num(rev["valor"]),
              f"{c.num(n_excl)} se excluyen del KPI que distorsionan y {c.num(len(at) - n_excl)} se quedan · {previo(rev_ant, 'municipalidades')}",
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
                     "Más de 100 % = el ESAT reporta más que el SIAF; menos = reporta menos. Banda = meta 95–105 %.")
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
        fuera = g[~g["valor"].between(95, 105)]["grupo"].tolist()
        u = kpis.universo(K["A.2"], BG, A)
        u = u[u["clasificacion"].isin(fuera)].assign(dif=lambda d: d["recaudacion_esat"] - d["predial"])
        u = u.loc[u["dif"].abs().sort_values(ascending=False).index[:4]]
        st.caption("Los que más difieren en los grupos en rojo: " + ", ".join(u["distrito"].str.title()) + "." if len(u)
                   else "Todos los grupos están dentro de la meta.")

# ── Fila 2 ──────────────────────────────────────────────────────────────────
g3, g4 = st.columns(2)

with g3, st.container(border=True):
    c.titulo_grafico("Registros a revisar, 2020–2025", "Valores fuera de lo esperado. Solo se excluye lo imposible o muy improbable.")
    s = pd.DataFrame([{"anio": a, "queda": int((casos["anio"].eq(a) & ~casos["excluido"]).sum()),
                       "sale": int((casos["anio"].eq(a) & casos["excluido"]).sum())} for a in ANIOS])
    fig = go.Figure()
    for col, n, color in [("queda", "Se queda en el KPI", c.AZUL), ("sale", "Se excluye del KPI", c.ROJO)]:
        fig.add_trace(go.Bar(x=s["anio"], y=s[col], name=n, marker=dict(color=color, line=dict(color="white", width=1)),
                             text=[c.num(v) if v >= 12 else "" for v in s[col]], textposition="inside", textangle=0, textfont=dict(color="white"),
                             hovertemplate=f"{n}<br>%{{x}}: %{{y:.0f}}<extra></extra>"))
    tot = s["queda"] + s["sale"]
    fig.add_trace(go.Scatter(x=s["anio"], y=tot, mode="text", text=[f"<b>{c.num(v)}</b>" for v in tot], textposition="top center",
                             textfont=dict(color=c.TEXTO), hoverinfo="skip", showlegend=False, cliponaxis=False))
    c.estilo(fig, alto=340, leyenda=True)
    fig.update_layout(barmode="stack", bargap=0.35, margin=dict(t=50))
    fig.update_xaxes(tickmode="array", tickvals=ANIOS)
    fig.update_yaxes(range=[0, max(tot.max() * 1.2, 5)])
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with g4, st.container(border=True):
    c.titulo_grafico(f"¿Qué tan completo llega el dato de cada fuente?, {A}",
                     "% de municipalidades. SIAF y RENAMU: todas; SISMEPRE (ESAT y cuestionario): solo las de la meta del predial.")
    d = B.B[B.B["anio"] == A].copy()
    meses = B.BM[B.BM["anio"] == A].groupby("ubigeo")["mes"].nunique()
    d["meses_siaf"] = d["ubigeo"].map(meses)
    meta = d["meta_predial"] == "Sí"
    # fuente: (universo, informó, completo)
    FUENTES = {"SIAF": (d["en_siaf"].notna(), d["en_siaf"] == 1, d["meses_siaf"] >= B.ult_mes[A]),
               "RENAMU": (d["en_renamu"].notna(), d["en_renamu"] == 1, d["gas_corrientes"].notna()),
               "SISMEPRE · ESAT": (meta, d["en_esat"] == 1, d["anio_completo"] == 1)}
    if A >= 2022:
        FUENTES["SISMEPRE · cuestionario"] = (meta, d["en_cuestionario"] == 1, d["practicas_tributarias"].notna())
    filas = []
    for n, (uni, informo, completo) in FUENTES.items():
        filas.append({"fuente": n, "total": int(uni.sum()), "Completo": int((uni & informo & completo).sum()),
                      "Incompleto": int((uni & informo & ~completo).sum()), "No informó": int((uni & ~informo).sum())})
    s = pd.DataFrame(filas)
    s = s[s["total"] > 0].iloc[::-1]
    fig = go.Figure()
    for col, color in [("Completo", c.AZUL), ("Incompleto", c.CLARO), ("No informó", "#bdbdbd")]:
        p = 100 * s[col] / s["total"]
        fig.add_trace(go.Bar(y=s["fuente"], x=p, orientation="h", name=col, marker=dict(color=color, line=dict(color="white", width=1)),
                             customdata=np.stack([s[col], s["total"]], axis=1), text=[c.fmt(v, "porcentaje", 0) if v >= 6 else "" for v in p],
                             textposition="inside", textangle=0, insidetextanchor="middle",
                             textfont=dict(color="white" if col == "Completo" else c.TEXTO),
                             hovertemplate=f"%{{y}} · {col.lower()}: %{{customdata[0]:,.0f}} de %{{customdata[1]:,.0f}} (%{{x:.1f}} %)<extra></extra>"))
    for _, r in s.iterrows():
        fig.add_annotation(x=100, y=r["fuente"], xanchor="left", xshift=6, showarrow=False, align="left", font=dict(size=11, color=c.TEXTO),
                           text=f"{c.num(r['total'])} munic.")
    c.estilo(fig, alto=340, leyenda=True)
    fig.update_layout(barmode="stack", bargap=0.35, margin=dict(t=40, r=80), legend=dict(traceorder="normal"))
    fig.update_xaxes(range=[0, 100], ticksuffix=" %", showgrid=True, gridcolor=c.REJILLA)
    fig.update_yaxes(tickfont=dict(size=12, color=c.TEXTO), showgrid=False)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    if A >= 2022:
        n_resp = " · ".join(f"{a}: {c.num(kpis.valor_total(K['A.5'], B, a)['valor'])}" for a in range(2022, 2026))
        st.caption(f"Respondieron las 6 prácticas del cuestionario: {n_resp}. Como el grupo cambia, sus KPIs se comparan con cuidado entre años.")

# ── Registros a revisar: la lista ───────────────────────────────────────────
NOMBRE_KPI = {k["id"]: k["nombre"] for k in CAT["kpis"]}

with st.container(border=True):
    c.titulo_grafico(f"Los {c.num(len(at))} registros a revisar, {A}",
                     "Ninguno se borra. Los que se excluyen solo salen del KPI que distorsionan.")
    if at.empty:
        st.info("Sin registros a revisar para esta selección.")
    else:
        ver = st.radio("Ver", ["Todos", "Se excluyen", "Se quedan"], horizontal=True, key="da_ver", label_visibility="collapsed",
                       format_func=lambda x: f"{x} ({c.num({'Todos': len(at), 'Se excluyen': n_excl, 'Se quedan': len(at) - n_excl}[x])})")
        v = at if ver == "Todos" else at[at["excluido"] == (ver == "Se excluyen")]
        # Primero los excluidos y los montos más grandes; los conteos (predios, personas) después
        v = v.assign(_x=~v["excluido"], _o=v["unidad"].ne("soles"), _v=v["valor"].abs()).sort_values(["_x", "_o", "_v"], ascending=[True, True, False])
        valor = lambda x, u: "sin dato" if pd.isna(x) else c.fmt(x, u)
        st.dataframe(pd.DataFrame({
            "Municipalidad": [f"{a.title()} ({c.nombre_depto(b)})" for a, b in zip(v["distrito"], v["departamento"])],
            "Qué pasa": v["tipo"].values,
            "Reportó": [valor(x, u) for x, u in zip(v["valor"], v["unidad"])],
            "Frente a": [valor(x, u) for x, u in zip(v["referencia"], v["unidad"])],
            "¿Se excluye?": ["Sí" if x else "No" for x in v["excluido"]],
            "KPI del que sale, o por qué se queda": [" · ".join(NOMBRE_KPI[i] for i in k.split(", ")) if k else tr
                                                     for k, tr in zip(v["kpis"], v["tratamiento"])],
            "Qué se compara": [f"{a} / {b}" for a, b in zip(v["valor_es"], v["referencia_es"])]}),
            hide_index=True, width="stretch", height=350)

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

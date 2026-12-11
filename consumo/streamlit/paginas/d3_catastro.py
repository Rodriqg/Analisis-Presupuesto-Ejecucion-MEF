"""Dashboard 3 — Catastro y fiscalización predial (KPIs 3.0 a 3.5)."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import comun as c
from src import kpis

ANIOS = list(range(2022, 2026))           # la fiscalización y el catastro vienen del cuestionario SISMEPRE (2022–2025)

c.cabecera("Dashboard 3 · Catastro y fiscalización predial",
           "¿Qué capacidad tienen las municipalidades para identificar y fiscalizar sus predios, y qué resultados obtienen?")
f = c.filtros(ANIOS, 2025, "d3")
B = c.base().filtrar(f["ubigeos"])
BG = c.base().filtrar(f["ubigeos_geo"])   # solo ubicación: para comparar clasificaciones
A = f["anio"]
K = {i: c.kpi(i) for i in ["3.0", "3.1", "3.2", "3.3", "3.4", "3.5a", "3.5b", "3.5c"]}
elegida = None if f["clasificacion"] == "Todas" else f["clasificacion"]
ambito = "Perú" if f["departamento"] == "Todos" else "Selección"

if B.B.empty:
    st.warning("No hay municipalidades con esos filtros.")
    st.stop()


def ant(id_):
    return kpis.valor_total(K[id_], B, A - 1) if A - 1 in ANIOS else {"valor": np.nan}


def meta_sube(v, v_ant):
    return None if pd.isna(v) or pd.isna(v_ant) else bool(v >= v_ant)


def previo(v_ant, unidad):
    return f"{A - 1}: {c.fmt(v_ant, unidad)}" if not pd.isna(v_ant) else "sin año anterior"


def vacio(g) -> bool:
    if g is None or g.empty or g["valor"].isna().all():
        st.info("Sin datos para esta selección (no respondió el cuestionario o le falta el dato).")
        return True
    return False


# ── Tarjetas ────────────────────────────────────────────────────────────────
pf, pf_ant = kpis.valor_total(K["3.0"], B, A), ant("3.0")
fi, fi_ant = kpis.valor_total(K["3.1"], B, A), ant("3.1")
co, co_ant = kpis.valor_total(K["3.2"], B, A), ant("3.2")

t = st.columns(3)
with t[0]:
    c.tarjeta("Predios fiscalizados", c.num(pf["valor"]) if pf["n_municipalidades"] else "—",
              f"por {c.num(pf['n_municipalidades'])} municipalidades con dato válido · {previo(pf_ant['valor'], 'predios')}"
              if pf["n_municipalidades"] else "No respondió el cuestionario.")
with t[1]:
    c.tarjeta("Municipalidades que fiscalizan", c.fmt(fi["valor"], "porcentaje"),
              f"al menos un predio · {previo(fi_ant['valor'], 'porcentaje')}",
              meta=meta_sube(fi["valor"], fi_ant["valor"]), meta_texto=f"no bajar frente a {A - 1}")
with t[2]:
    anios_padron = 100 / co["valor"] if co["valor"] and not pd.isna(co["valor"]) else np.nan
    c.tarjeta("Cobertura de fiscalización", c.fmt(co["valor"], "porcentaje"),
              f"de los predios afectos (≈ {c.num(anios_padron)} años para todo el padrón) · {previo(co_ant['valor'], 'porcentaje')}"
              if not pd.isna(anios_padron) else "sin predios afectos o sin fiscalización registrada",
              meta=meta_sube(co["valor"], co_ant["valor"]), meta_texto=f"no bajar frente a {A - 1}")
st.markdown(f'<span class="nota">{f["texto"]} · Fiscalización y catastro: cuestionario SISMEPRE; predios afectos: ESAT.</span>',
            unsafe_allow_html=True)

# ── Fila 1 ──────────────────────────────────────────────────────────────────
g1, g2 = st.columns(2)

with g1, st.container(border=True):
    c.titulo_grafico(f"Municipalidades que fiscalizan, por tamaño del equipo de rentas, {A}",
                     "% con al menos un predio fiscalizado. Meta: no bajar frente al año anterior.")
    g = kpis.por_grupo(K["3.1"], B, A, "tramo_equipo_rentas")
    if not vacio(g):
        g = g[g["grupo"].notna() & (g["grupo"] != "Sin dato")]
        fig = c.columnas([f"{x} personas" for x in g["grupo"]], g["valor"], [c.fmt(v, "porcentaje", 0) for v in g["valor"]],
                         "%{x}: %{y:.1f} %<br>%{customdata[0]:.0f} de %{customdata[1]:.0f} municipalidades<extra></extra>",
                         customdata=np.stack([g["numerador"], g["denominador"]], axis=1),
                         ref=fi["valor"], ref_texto=f"<b>{c.fmt(fi['valor'], 'porcentaje')}</b><br>{'Perú' if f['sin_filtro'] else 'Selección'}<br>(todas)")
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with g2, st.container(border=True):
    c.titulo_grafico(f"Deuda generada por fiscalización respecto al predial, por clasificación, {A}",
                     "Σ deuda determinada ÷ Σ predial recaudado. Es deuda detectada, no cobrada; sin casos mayores a 100 %.")
    g = kpis.por_grupo(K["3.3"], BG, A, "clasificacion")
    if not vacio(g):
        g = g.dropna(subset=["valor"])
        ref = kpis.valor_total(K["3.3"], BG, A)["valor"]
        fig = c.columnas(g["grupo"].map(c.corto), g["valor"], [c.fmt(v, "porcentaje") for v in g["valor"]],
                         "%{x}: %{y:.1f} %<br>Deuda: S/ %{customdata[0]:,.1f} M de S/ %{customdata[1]:,.1f} M de predial"
                         "<br>%{customdata[2]} municipalidades<extra></extra>",
                         customdata=np.stack([g["numerador"] / 1e6, g["denominador"] / 1e6, g["n_municipalidades"]], axis=1),
                         colores=[c.AZUL if elegida in (None, x) else c.CLARO for x in g["grupo"]],
                         ref=ref, ref_texto=f"<b>{c.fmt(ref, 'porcentaje')}</b><br>{ambito}<br>(todas)")
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

# ── Fila 2 ──────────────────────────────────────────────────────────────────
g3, g4 = st.columns(2)

with g3, st.container(border=True):
    c.titulo_grafico(f"Predios por trabajador de rentas, por clasificación, {A}",
                     "Predios afectos ÷ equipo de rentas de la municipalidad típica (mediana). "
                     "Meta: no superar la mediana nacional (rojo = más carga).")
    g = kpis.por_grupo(K["3.4"], BG, A, "clasificacion")
    if not vacio(g):
        g = g.dropna(subset=["valor"])
        ref_nac = kpis.valor_total(K["3.4"], c.base(), A)["valor"]          # la meta es contra la mediana nacional
        claro = {c.AZUL: c.CLARO, c.ROJO: "#f6b2b2"}
        colores = [c.ROJO if v > ref_nac else c.AZUL for v in g["valor"]]
        colores = [col if elegida in (None, x) else claro[col] for col, x in zip(colores, g["grupo"])]
        fig = c.columnas(g["grupo"].map(c.corto), g["valor"], [c.num(v) for v in g["valor"]],
                         "%{x}: %{y:,.0f} predios por trabajador<br>%{customdata} municipalidades<extra></extra>",
                         customdata=g["n_municipalidades"], colores=colores, eje_pct=False,
                         ref=ref_nac, ref_texto=f"<b>{c.num(ref_nac)}</b><br>Mediana<br>del Perú")
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with g4, st.container(border=True):
    c.titulo_grafico(f"Brecha catastral por clasificación, {A} (% de municipalidades)",
                     "La línea une tener plan, usar el catastro en el predial y tener área. Meta: que el uso se acerque al área.")
    series = [("3.5c", "Tiene plan catastral", c.AGUA), ("3.5b", "Usa el catastro en el predial", c.NARANJA),
              ("3.5a", "Tiene área de catastro", c.AZUL)]
    partes = [kpis.por_grupo(K[i], BG, A, "clasificacion").assign(serie=n) for i, n, _ in series]
    g = pd.concat([x for x in partes if not x.empty]) if any(not x.empty for x in partes) else None
    if not vacio(g):
        g = g.dropna(subset=["valor"])
        tot = {i: kpis.valor_total(K[i], BG, A) for i, _, _ in series}
        filas = [(f"<b>{ambito}</b>", {n: tot[i]["valor"] for i, n, _ in series}, {n: tot[i]["n_municipalidades"] for i, n, _ in series})]
        for cl, x in sorted(g.groupby("grupo"), key=lambda t: BG.orden["clasificacion"].get(t[0], 99)):
            filas.append((c.corto(cl) if elegida in (None, cl) else f"<span style='color:#9a9a9a'>{c.corto(cl)}</span>",
                          dict(zip(x["serie"], x["valor"])), dict(zip(x["serie"], x["denominador"]))))
        filas = filas[::-1]                                   # el total arriba
        y = [f for f, _, _ in filas]
        fig = go.Figure()
        for f_, v, _ in filas:
            xs = [v[n] for _, n, _ in series if n in v and not pd.isna(v[n])]
            fig.add_trace(go.Scatter(x=[min(xs), max(xs)] if xs else [], y=[f_] * (2 if xs else 0), mode="lines",
                                     line=dict(color="#c9c9c9", width=3), hoverinfo="skip", showlegend=False))
        for _, n, color in series:
            fig.add_trace(go.Scatter(x=[v.get(n) for _, v, _ in filas], y=y, mode="markers", name=n,
                                     marker=dict(size=13, color=color, line=dict(color="white", width=2)),
                                     customdata=[d.get(n) for _, _, d in filas],
                                     hovertemplate=f"%{{y}} · {n.lower()}: %{{x:.0f}} %<br>de %{{customdata:.0f}} municipalidades<extra></extra>"))
        c.estilo(fig, alto=360, leyenda=True)
        fig.update_layout(margin=dict(t=56), legend=dict(traceorder="reversed"))
        fig.update_xaxes(range=[-2, 102], ticksuffix=" %", showgrid=True, gridcolor=c.REJILLA)
        fig.update_yaxes(tickfont=dict(size=12, color=c.TEXTO), showgrid=False)
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

# ── Verificación con Gold ───────────────────────────────────────────────────
if f["sin_filtro"]:
    fk = c.fact_kpi()
    ref = fk[fk["es_total"] & (fk["anio"] == A)].set_index("id_kpi")["valor"]
    vivos = {"3.0": pf["valor"], "3.1": fi["valor"], "3.2": co["valor"]}
    ok = all(np.isclose(v, ref[i], rtol=1e-9) for i, v in vivos.items())
    st.caption(("✔ Las tarjetas coinciden con fact_kpi (Gold)." if ok else "✖ Las tarjetas NO coinciden con fact_kpi: revisar.")
               + " Con filtros, los KPIs se calculan en vivo con las mismas fórmulas (data/gold/kpis.yaml).")
else:
    st.caption("Con filtros, los KPIs se calculan en vivo con las fórmulas de data/gold/kpis.yaml.")

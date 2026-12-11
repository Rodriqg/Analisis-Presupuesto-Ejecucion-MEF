"""Dashboard 2 — Gestión tributaria (KPIs 2.0 a 2.4)."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import comun as c
from src import kpis

ANIOS = list(range(2020, 2026))
CUESTIONARIO = range(2022, 2026)          # 2.2 y 2.3 dependen del cuestionario SISMEPRE (2022–2025)

c.cabecera("Dashboard 2 · Gestión tributaria",
           "¿Quién tiene capacidad para cobrar sus tributos, y a las que se organizan mejor les rinde?")
f = c.filtros(ANIOS, 2025, "d2")
B = c.base().filtrar(f["ubigeos"])
BG = c.base().filtrar(f["ubigeos_geo"])   # solo ubicación: para comparar clasificaciones
A = f["anio"]
K = {i: c.kpi(i) for i in ["2.0", "2.1", "2.2", "2.3", "2.4"]}
elegida = None if f["clasificacion"] == "Todas" else f["clasificacion"]
ambito = "Perú" if f["sin_filtro"] else "selección"

if B.B.empty:
    st.warning("No hay municipalidades con esos filtros.")
    st.stop()


def miles(v: float) -> str:
    return "—" if pd.isna(v) else f"S/ {c.num(v / 1e3)} mil"


def meta_sube(v, v_ant):
    return None if pd.isna(v) or pd.isna(v_ant) else bool(v >= v_ant)


# ── Una sola municipalidad: se cuenta su historia y se compara con las demás ─
# (los porcentajes por grupo no sirven: con una sola solo pueden ser 0 % o 100 %)
PRACTICAS = {"usa_catastro": "Usa el catastro para el predial", "segmenta_deuda": "Segmenta la deuda",
             "estrategia_cobranza": "Estrategia de cobranza", "proc_fiscalizacion": "Procedimiento de fiscalización",
             "indicador_morosidad": "Indicador de morosidad", "pago_internet": "Pago por internet"}
una = f["ubigeo"] is not None
if una:
    muni = B.B.assign(anio=B.B["anio"].astype(int)).drop_duplicates("anio").set_index("anio").reindex(ANIOS)
    yo = muni.loc[A]
    nombre, clase = f["distrito"].title(), yo["clasificacion"]
    BP = c.base()                                     # todo el Perú, para comparar
    equipo, equipo_sis = yo["personal_rentas"], yo["personal_atm"]
    # El equipo del RENAMU y el del SISMEPRE difieren 3 veces o más: el dato es dudoso
    duda = bool(pd.notna(equipo) and pd.notna(equipo_sis) and max(equipo, equipo_sis) >= 5
                and max(equipo, equipo_sis) >= 3 * min(equipo, equipo_sis))


# ── Tarjetas ────────────────────────────────────────────────────────────────
pre = kpis.valor_total(K["2.0"], B, A)
pre_ant = kpis.valor_total(K["2.0"], B, A - 1, B.ult_mes[A]) if A - 1 in B.ult_mes else {"valor": np.nan}
xt, xt_ant = kpis.valor_total(K["2.1"], B, A), kpis.valor_total(K["2.1"], B, A - 1)
hay_cuest = A in CUESTIONARIO
pr = kpis.valor_total(K["2.2"], B, A) if hay_cuest else {"valor": np.nan, "denominador": 0, "numerador": 0}
pr_ant = kpis.valor_total(K["2.2"], B, A - 1) if A - 1 in CUESTIONARIO else {"valor": np.nan}

t = st.columns(3)
with t[0]:
    var = (pre["valor"] / pre_ant["valor"] - 1) * 100 if pre_ant["valor"] else np.nan
    c.tarjeta("Predial recaudado", c.fmt(pre["valor"], "soles"),
              f"{'▲' if var >= 0 else '▼'} {c.num(abs(var), 1)} % frente a {A - 1}" if not pd.isna(var) else "sin año anterior")
with t[1]:
    if una:
        c.tarjeta("Recaudación predial por trabajador de rentas", miles(xt["valor"]),
                  ("sin dato del equipo de rentas" if pd.isna(equipo) else f"equipo de rentas: {c.num(equipo)} {'persona' if equipo == 1 else 'personas'}")
                  + (f" · {A - 1}: {miles(xt_ant['valor'])}" if not pd.isna(xt_ant["valor"]) else "")
                  + (f"<br>⚠ Dato por confirmar: el SISMEPRE declara {c.num(equipo_sis)}" if duda else ""),
                  meta=None if duda else meta_sube(xt["valor"], xt_ant["valor"]), meta_texto=f"no bajar frente a {A - 1}")
    else:
        c.tarjeta("Recaudación predial por trabajador de rentas", miles(xt["valor"]),
                  f"mediana de {c.num(xt['n_municipalidades'])} con predial y equipo de rentas · "
                  + (f"{A - 1}: {miles(xt_ant['valor'])}" if not pd.isna(xt_ant["valor"]) else "sin año anterior"),
                  meta=meta_sube(xt["valor"], xt_ant["valor"]), meta_texto=f"no bajar frente a {A - 1}")
with t[2]:
    if una and hay_cuest and pd.notna(yo["practicas_tributarias"]):
        antes = muni["practicas_tributarias"].get(A - 1, np.nan)
        c.tarjeta("Prácticas tributarias que aplica", f"{c.num(yo['practicas_tributarias'])} de 6",
                  f"{A - 1}: {c.num(antes)} de 6" if pd.notna(antes) else "sin año anterior",
                  meta=meta_sube(yo["practicas_tributarias"], antes), meta_texto=f"no bajar frente a {A - 1}")
    elif hay_cuest and pr["denominador"]:
        c.tarjeta("Municipalidades con 4 o más prácticas tributarias", c.fmt(pr["valor"], "porcentaje"),
                  f"{c.num(pr['numerador'])} de las {c.num(pr['denominador'])} que respondieron las 6 preguntas · "
                  + (f"{A - 1}: {c.fmt(pr_ant['valor'], 'porcentaje')}" if not pd.isna(pr_ant["valor"]) else "sin año anterior"),
                  meta=meta_sube(pr["valor"], pr_ant["valor"]), meta_texto=f"no bajar frente a {A - 1}")
    else:
        c.tarjeta("Municipalidades con 4 o más prácticas tributarias", "—",
                  "El cuestionario de prácticas existe desde 2022." if not hay_cuest
                  else "Ninguna municipalidad de la selección respondió el cuestionario.")
st.markdown(f'<span class="nota">{f["texto"]} · {c.num(pre["n_municipalidades"])} municipalidades con SIAF en {A}. '
            f'Prácticas: 6 preguntas del cuestionario SISMEPRE.</span>', unsafe_allow_html=True)


def sin_datos(g) -> bool:
    """Avisa y devuelve True si no hay nada que graficar."""
    if not hay_cuest:
        st.info(f"Sin datos en {A}: el cuestionario de prácticas (SISMEPRE) existe desde 2022.")
        return True
    if g is None or g.empty:
        st.info("Sin datos para esta selección (no respondió el cuestionario).")
        return True
    return False


# ── Fila 1 ──────────────────────────────────────────────────────────────────
g1, g2 = st.columns(2)

def historia_equipo() -> None:
    """Gráfico 1 con una municipalidad: su predial por trabajador año a año, con el tamaño de su equipo."""
    c.titulo_grafico(f"{nombre}: recaudación predial por trabajador de rentas, 2020–2025 (miles de S/)",
                     "Debajo de cada año, las personas de su oficina de rentas según el RENAMU.")
    v = [kpis.valor_total(K["2.1"], B, a)["valor"] for a in ANIOS]
    if pd.isna(v).all():
        st.info("No se puede calcular: no tiene predial o personal de rentas en ningún año.")
        return
    pers = ["sin dato" if pd.isna(x) else f"{c.num(x)} pers." for x in muni["personal_rentas"]]
    ref = kpis.valor_total(K["2.1"], BP.filtrar(set(BP.B.loc[BP.B["clasificacion"] == clase, "ubigeo"])), A)["valor"]
    fig = c.columnas([f"{'<b>' if a == A else ''}{a}{'</b>' if a == A else ''}<br>{p}" for a, p in zip(ANIOS, pers)], [x / 1e3 for x in v],
                     ["" if pd.isna(x) else c.num(x / 1e3, 0 if x >= 1e4 else 1) for x in v], "%{x}: S/ %{y:,.1f} mil por trabajador<extra></extra>", eje_pct=False,
                     colores=[c.AZUL if a == A else c.CLARO for a in ANIOS],
                     ref=ref / 1e3, ref_texto=f"<b>S/ {c.num(ref / 1e3)} mil</b><br>Mediana {c.corto(clase)}<br>{A}")
    fig.update_xaxes(type="category", tickangle=0, tickfont=dict(size=11))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    if duda:
        st.caption(f"⚠ En {A} el RENAMU dice {c.num(equipo)} y el SISMEPRE {c.num(equipo_sis)} trabajadores: confirmar antes de concluir.")


def historia_practicas() -> None:
    """Gráfico 2 con una municipalidad: qué prácticas aplica cada año (✔ / ✖)."""
    n = yo["practicas_tributarias"]
    pers = "" if pd.isna(equipo) else f", con {c.num(equipo)} {'persona' if equipo == 1 else 'personas'} en rentas"
    c.titulo_grafico(f"{nombre}: " + (f"aplica {c.num(n)} de 6 prácticas tributarias, {A}{pers}" if hay_cuest and pd.notna(n)
                                      else f"prácticas tributarias, sin respuesta en {A}"),
                     f"Cumple el indicador con 4 o más. Última columna: % de municipalidades {c.corto(clase)} que la aplican.")
    d = muni.reindex(CUESTIONARIO)
    if d["practicas_tributarias"].isna().all():
        st.info("No respondió el cuestionario del SISMEPRE en ningún año.")
        return
    a_ref = A if hay_cuest else max(CUESTIONARIO)
    grupo = BP.B[(BP.B["anio"] == a_ref) & (BP.B["clasificacion"] == clase) & BP.B["practicas_tributarias"].notna()]
    cols = [f"{'<b>' if a == A else ''}{a}{'</b>' if a == A else ''}<br>" + ("—" if pd.isna(x) else f"{c.num(x)} de 6")
            for a, x in d["practicas_tributarias"].items()] + [f"{c.corto(clase)}<br>{a_ref}"]
    filas = list(PRACTICAS)[::-1]
    z = [[0.5 if pd.isna(d.at[a, p]) else float(d.at[a, p]) for a in d.index] + [None] for p in filas]
    txt = [["—" if pd.isna(d.at[a, p]) else "✔" if d.at[a, p] == 1 else "✖" for a in d.index]
           + [c.fmt(100 * grupo[p].mean(), "porcentaje", 0)] for p in filas]
    color = [["white" if x == "✔" else c.TEXTO_2 for x in fila[:-1]] + [c.TEXTO] for fila in txt]
    ys = [PRACTICAS[p] for p in filas]
    fig = go.Figure(go.Heatmap(x=cols, y=ys, z=z, zmin=0, zmax=1, showscale=False, xgap=3, ygap=3, hoverinfo="skip",
                               colorscale=[[0, "#f3d3d3"], [0.49, "#f3d3d3"], [0.5, "#eeeeee"], [0.51, "#eeeeee"], [0.52, c.AZUL], [1, c.AZUL]]))
    for i, y in enumerate(ys):
        for k, x in enumerate(cols):
            fig.add_annotation(x=x, y=y, text=txt[i][k], showarrow=False, font=dict(size=15 if k < len(cols) - 1 else 13, color=color[i][k]))
    c.estilo(fig, alto=330)
    fig.update_xaxes(side="top", type="category", tickfont=dict(color=c.TEXTO, size=12), linecolor="rgba(0,0,0,0)")
    fig.update_yaxes(tickfont=dict(color=c.TEXTO, size=12), showgrid=False)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


with g1, st.container(border=True):
    if una:
        historia_equipo()
    else:
        c.titulo_grafico(f"Recaudación predial por trabajador de rentas, por clasificación, {A} (miles de S/)",
                         "Predial ÷ equipo de rentas de la municipalidad típica (mediana). Meta: no bajar frente al año anterior.")
        g = kpis.por_grupo(K["2.1"], BG, A, "clasificacion")
        if g.empty:
            st.info("Sin municipalidades con equipo de rentas y predial en esta selección.")
        else:
            ref = kpis.valor_total(K["2.1"], BG, A)["valor"]
            fig = c.columnas(g["grupo"].map(c.corto), g["valor"] / 1e3, [c.num(v / 1e3) for v in g["valor"]],
                             "%{x}: S/ %{y:,.1f} mil por trabajador<br>%{customdata} municipalidades<extra></extra>",
                             customdata=g["n_municipalidades"], eje_pct=False,
                             colores=[c.AZUL if elegida in (None, x) else c.CLARO for x in g["grupo"]],
                             ref=ref / 1e3, ref_texto=f"<b>S/ {c.num(ref / 1e3)} mil</b><br>Mediana<br>{'del Perú' if f['departamento'] == 'Todos' else 'de la selección'}")
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with g2, st.container(border=True):
    if una:
        historia_practicas()
    else:
        c.titulo_grafico(f"Municipalidades con 4 o más prácticas tributarias, por tamaño del equipo de rentas, {A}",
                         "De las que respondieron las 6 preguntas del cuestionario. Meta: no bajar frente al año anterior.")
        g = kpis.por_grupo(K["2.2"], B, A, "tramo_equipo_rentas") if hay_cuest else None
        if not sin_datos(g):
            g = g[g["grupo"].notna() & (g["grupo"] != "Sin dato")]
            fig = c.columnas([f"{x} personas" for x in g["grupo"]], g["valor"], [c.fmt(v, "porcentaje", 0) for v in g["valor"]],
                             "%{x}: %{y:.1f} %<br>%{customdata[0]:.0f} de %{customdata[1]:.0f} municipalidades<extra></extra>",
                             customdata=np.stack([g["numerador"], g["denominador"]], axis=1),
                             ref=pr["valor"], ref_texto=f"<b>{c.fmt(pr['valor'], 'porcentaje')}</b><br>{ambito.capitalize()}<br>(todas)")
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

# ── Fila 2 ──────────────────────────────────────────────────────────────────
g3, g4 = st.columns(2)

with g3, st.container(border=True):
    c.titulo_grafico(f"Autonomía fiscal según nivel de prácticas tributarias, {A}",
                     f"Todo el Perú (mediana). Barra oscura: el nivel de {nombre}; línea: su propia autonomía." if una else
                     "Ingresos propios ÷ ingreso del año de la municipalidad típica (mediana), no de todas juntas. "
                     "Meta: que suba con más prácticas.")
    g = kpis.por_grupo(K["2.3"], BP if una else B, A, "nivel_practicas") if hay_cuest else None
    if not sin_datos(g):
        g = g[g["grupo"].notna() & (g["grupo"] != "Sin dato")]
        ref = 100 * yo["autonomia"] if una else kpis.valor_total(K["2.3"], B, A)["valor"]
        fig = c.columnas([f"{x} prácticas" for x in g["grupo"]], g["valor"], [c.fmt(v, "porcentaje", 0) for v in g["valor"]],
                         "%{x}: %{y:.1f} %<br>%{customdata} municipalidades<extra></extra>", customdata=g["n_municipalidades"],
                         colores=[c.CLARO if una and x != yo["nivel_practicas"] else c.AZUL for x in g["grupo"]],
                         ref=ref, ref_texto=f"<b>{c.fmt(ref, 'porcentaje')}</b><br>" + (nombre if una else f"Mediana<br>{'del Perú' if f['sin_filtro'] else 'selección'}"))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with g4, st.container(border=True):
    c.titulo_grafico(f"Participación del impuesto predial en los ingresos propios, por clasificación, {A}",
                     f"Todo el Perú. Barra oscura: la clasificación de {nombre}; línea: su propio valor." if una else
                     "Σ predial ÷ Σ ingresos propios. Meta: no bajar frente al año anterior.")
    g = kpis.por_grupo(K["2.4"], BP if una else BG, A, "clasificacion").dropna(subset=["valor"])
    if g.empty:
        st.info("Sin datos para esta selección.")
        st.stop()
    ref = kpis.valor_total(K["2.4"], BG, A)["valor"]
    fig = c.columnas(g["grupo"].map(c.corto), g["valor"], [c.fmt(v, "porcentaje", 0) for v in g["valor"]],
                     "%{x}: %{y:.1f} %<br>Predial: S/ %{customdata[0]:,.0f} M de S/ %{customdata[1]:,.0f} M propios<extra></extra>",
                     customdata=np.stack([g["numerador"] / 1e6, g["denominador"] / 1e6], axis=1),
                     colores=[c.AZUL if (clase if una else elegida) in (None, x) else c.CLARO for x in g["grupo"]],
                     ref=ref, ref_texto=f"<b>{c.fmt(ref, 'porcentaje')}</b><br>" + (nombre if una else f"{'Perú' if f['departamento'] == 'Todos' else 'Selección'}<br>(todas)"))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

# ── Verificación con Gold ───────────────────────────────────────────────────
if f["sin_filtro"]:
    fk = c.fact_kpi()
    ref = fk[fk["es_total"] & (fk["anio"] == A)].set_index("id_kpi")["valor"]
    vivos = {"2.0": pre["valor"], "2.1": xt["valor"], **({"2.2": pr["valor"]} if hay_cuest else {})}
    ok = all(np.isclose(v, ref[i], rtol=1e-9) for i, v in vivos.items())
    st.caption(("✔ Las tarjetas coinciden con fact_kpi (Gold)." if ok else "✖ Las tarjetas NO coinciden con fact_kpi: revisar.")
               + " Con filtros, los KPIs se calculan en vivo con las mismas fórmulas (data/gold/kpis.yaml).")
else:
    st.caption("Con filtros, los KPIs se calculan en vivo con las fórmulas de data/gold/kpis.yaml.")

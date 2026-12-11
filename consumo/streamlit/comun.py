"""Piezas comunes de los dashboards: datos de Gold, filtros, tarjetas, formato y estilo de los gráficos.

La app solo lee de Gold (data/gold). Los KPIs se calculan con src/kpis.py, el mismo motor que
escribe fact_kpi en el notebook 07: sin filtros, cada número coincide con fact_kpi.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

RAIZ = next(p for p in Path(__file__).resolve().parents if (p / "ARQUITECTURA.md").exists())
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))
from src import kpis  # noqa: E402

GOLD = RAIZ / "data" / "gold"
AQUI = Path(__file__).parent

# Paleta (referencia validada de la guía de visualización: slots categóricos en orden fijo)
AZUL, NARANJA, AGUA = "#257de0", "#f47230", "#00b894"
TEXTO, TEXTO_2, REJILLA, SUPERFICIE = "#191919", "#666666", "#e6e6e6", "#ffffff"
SECUENCIAL = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
BUENO, MALO = "#008a17", "#c62828"
ROJO = "#ec4647"
# Divergente (polaridad alrededor de un punto neutro): rojo ↔ gris ↔ azul
DIVERGENTE = [[0, "#c62828"], [0.25, "#f2a0a0"], [0.5, "#efefef"], [0.75, "#84b9f3"], [1, "#1757ac"]]


# ── Datos ────────────────────────────────────────────────────────────────────
def version() -> float:
    """Última modificación de Gold o del motor, llave del caché: al re-ejecutar Gold la app lo relee sola. Si cambia src/, reiniciarla."""
    archivos = [*GOLD.glob("*.parquet"), GOLD / "kpis.yaml", Path(kpis.__file__)]
    return max(f.stat().st_mtime for f in archivos)


def base() -> kpis.Base:
    return _base(version())


@st.cache_resource(show_spinner="Cargando Gold…", max_entries=1)
def _base(v: float) -> kpis.Base:
    return kpis.construir_base(GOLD)


def catalogo() -> dict:
    return _catalogo(version())


@st.cache_resource(max_entries=1)
def _catalogo(v: float) -> dict:
    cat = kpis.cargar_catalogo(GOLD)
    cat["por_id"] = {k["id"]: k for k in cat["kpis"]}
    return cat


def fact_kpi() -> pd.DataFrame:
    return _leer("fact_kpi", version())


def municipalidades() -> pd.DataFrame:
    return _leer("dim_municipalidad", version())


@st.cache_data(max_entries=20)
def _leer(nombre: str, v: float) -> pd.DataFrame:
    return pd.read_parquet(GOLD / f"{nombre}.parquet")


@st.cache_data
def geo_departamentos() -> dict:
    g = json.load(open(AQUI / "datos" / "departamentos_peru.json", encoding="utf-8"))
    for f in g["features"]:   # el GeoJSON dice CALLAO; Gold usa el nombre oficial
        if f["properties"]["departamento"] == "CALLAO":
            f["properties"]["departamento"] = "PROVINCIA CONSTITUCIONAL DEL CALLAO"
    return g


def kpi(id_: str) -> dict:
    return catalogo()["por_id"][id_]


# ── Formato (es-PE: separador de miles con espacio fino, coma decimal) ───────
def num(v: float, dec: int = 0) -> str:
    if pd.isna(v):
        return "—"
    return f"{v:,.{dec}f}".replace(",", " ").replace(".", ",").replace(" ", " ")


def fmt(v: float, unidad: str, dec: int | None = None) -> str:
    if pd.isna(v):
        return "—"
    if unidad == "porcentaje":
        return f"{num(v, 1 if dec is None else dec)} %"
    if unidad == "soles":
        return f"S/ {num(v / 1e6, 0)} M" if abs(v) >= 1e7 else f"S/ {num(v, 0)}"
    if unidad == "indice":
        return num(v, 2)
    if unidad == "meses":
        return num(v, 1)
    return num(v, 0)


TILDES = {"ANCASH": "Áncash", "APURIMAC": "Apurímac", "HUANUCO": "Huánuco", "JUNIN": "Junín", "SAN MARTIN": "San Martín",
          "PROVINCIA CONSTITUCIONAL DEL CALLAO": "Callao"}


def nombre_depto(d: str) -> str:
    return TILDES.get(d) or d.title().replace(" De ", " de ").replace(" Del ", " del ")


# ── Estilo general ──────────────────────────────────────────────────────────
CSS = f"""
<style>
.block-container {{padding-top: 3.2rem; padding-bottom: 2rem; max-width: 1500px;}}
.cabecera {{background:#1f3a5f; color:#fff; border-radius:10px; padding:16px 24px; margin-bottom:6px;
            display:flex; justify-content:space-between; align-items:flex-start;}}
.cabecera h1 {{font-size:1.55rem; margin:0; padding:0; color:#fff; font-weight:700;}}
.cabecera p {{margin:4px 0 0 0; font-style:italic; opacity:.9;}}
.cabecera .fuentes {{font-size:.85rem; opacity:.85; white-space:nowrap; margin-left:16px;}}
.tarjeta {{background:{SUPERFICIE}; border:1px solid #e3e3e3; border-left:5px solid {AZUL}; border-radius:8px;
           padding:14px 20px; height:100%;}}
.tarjeta .t {{color:{TEXTO_2}; font-size:.95rem;}}
.tarjeta .v {{color:{TEXTO}; font-size:2.2rem; font-weight:700; line-height:1.25; margin:4px 0;}}
.tarjeta .s {{color:{TEXTO_2}; font-size:.85rem;}}
.tarjeta .ok {{color:{BUENO}; font-weight:600;}}
.tarjeta .no {{color:{MALO}; font-weight:600;}}
.nota {{color:{TEXTO_2}; font-size:.8rem;}}
div[data-testid="stVerticalBlockBorderWrapper"] {{background:{SUPERFICIE};}}
</style>
"""


def cabecera(titulo: str, pregunta: str, fuentes: str = "SIAF · RENAMU · SISMEPRE") -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(f'<div class="cabecera"><div><h1>{titulo}</h1><p>{pregunta}</p></div>'
                f'<div class="fuentes">{fuentes}</div></div>', unsafe_allow_html=True)


def tarjeta(titulo: str, valor: str, sub: str = "", meta: bool | None = None, meta_texto: str = "") -> None:
    icono = ""
    if meta is not None:
        icono = (f'<br><span class="ok">✔ Cumple la meta</span>' if meta else f'<br><span class="no">✖ No cumple la meta</span>')
        if meta_texto:
            icono += f'<span class="s">: {meta_texto}</span>'
    st.markdown(f'<div class="tarjeta"><div class="t">{titulo}</div><div class="v">{valor}</div>'
                f'<div class="s">{sub}{icono}</div></div>', unsafe_allow_html=True)


# ── Filtros (una fila arriba) ────────────────────────────────────────────────
def filtros(anios: list[int], anio_defecto: int, clave: str) -> dict:
    """Año, clasificación A–G y ubicación (departamento → provincia → distrito/municipalidad, encadenados).

    El distrito/municipalidad se puede buscar escribiendo aunque no se haya elegido departamento ni provincia;
    al elegirlo, departamento y provincia se completan solos. Cada distrito es una municipalidad (la provincial
    es la del distrito capital de la provincia)."""
    dm = municipalidades()
    k_dep, k_prov, k_dist = f"{clave}_dep", f"{clave}_prov", f"{clave}_dist"

    ss, k_clas = st.session_state, f"{clave}_clas"

    def completar_ubicacion():               # al elegir una municipalidad, fija su departamento y provincia
        fila = dm.loc[dm["ubigeo"] == ss.get(k_dist)]
        if len(fila):
            ss[k_dep], ss[k_prov] = fila["departamento"].iloc[0], fila["provincia"].iloc[0]

    def limpiar(*claves):                    # al cambiar un nivel, los de abajo vuelven a "Todas"/"Todos"
        for k in claves:
            ss[k] = "Todas" if k == k_prov else "Todos"

    # Descarta valores que ya no son válidos con los filtros de arriba (evita estados mezclados)
    v = dm if ss.get(k_clas, "Todas") == "Todas" else dm[dm["clasificacion"] == ss.get(k_clas)]
    if ss.get(k_dep, "Todos") not in ("Todos", *v["departamento"]):
        limpiar(k_dep, k_prov, k_dist)
    v = v if ss.get(k_dep, "Todos") == "Todos" else v[v["departamento"] == ss.get(k_dep)]
    if ss.get(k_dep, "Todos") == "Todos" and ss.get(k_prov, "Todas") != "Todas":
        limpiar(k_prov)
    if ss.get(k_prov, "Todas") not in ("Todas", *v["provincia"]):
        limpiar(k_prov, k_dist)
    v = v if ss.get(k_prov, "Todas") == "Todas" else v[v["provincia"] == ss.get(k_prov)]
    if ss.get(k_dist, "Todos") not in ("Todos", *v["ubigeo"]):
        limpiar(k_dist)

    c = st.columns(5)
    anio = c[0].selectbox("Año", anios, index=anios.index(anio_defecto), key=f"{clave}_anio")
    clases = ["Todas"] + sorted(dm["clasificacion"].unique(), key=lambda x: (x == "Sin clasificación", x))
    clas = c[1].selectbox("Clasificación de municipalidad (A–G)", clases, key=f"{clave}_clas",
                          format_func=lambda x: x if x in ("Todas", "Sin clasificación") else
                          f"{x} · {dm.loc[dm['clasificacion'] == x, 'clasificacion_nombre'].iloc[0]}")
    d = dm if clas == "Todas" else dm[dm["clasificacion"] == clas]
    dep = c[2].selectbox("Departamento", ["Todos"] + sorted(d["departamento"].dropna().unique()), key=k_dep,
                         format_func=lambda x: x if x == "Todos" else nombre_depto(x), on_change=limpiar, args=(k_prov, k_dist))
    if dep != "Todos":
        d = d[d["departamento"] == dep]
    prov = c[3].selectbox("Provincia", ["Todas"] + sorted(d["provincia"].dropna().unique()), key=k_prov,
                          format_func=str.title, disabled=dep == "Todos", on_change=limpiar, args=(k_dist,))
    if prov != "Todas":
        d = d[d["provincia"] == prov]
    d = d.sort_values(["tipo_municipalidad", "distrito"], ascending=[False, True])   # la provincial primero
    nombre = dict(zip(d["ubigeo"], [f"{x.title()} (provincial)" if t == "PROVINCIAL" else x.title()
                                    for x, t in zip(d["distrito"], d["tipo_municipalidad"])]))
    lugar = dict(zip(d["ubigeo"], [f" · {pv.title()}, {nombre_depto(dp)}" for pv, dp in zip(d["provincia"], d["departamento"])]))
    u = c[4].selectbox("Distrito / municipalidad", ["Todos"] + list(d["ubigeo"]), key=k_dist, on_change=completar_ubicacion,
                       format_func=lambda x: x if x == "Todos" else nombre[x] + ("" if prov != "Todas" else lugar[x]),
                       placeholder="Escribe para buscar")
    dist = "Todos"
    if u != "Todos":
        fila = dm.loc[dm["ubigeo"] == u].iloc[0]
        d, dist = d[d["ubigeo"] == u], fila["distrito"]
    # Solo la ubicación, sin la clasificación (para los gráficos que comparan clasificaciones)
    geo = dm if dep == "Todos" else dm[dm["departamento"] == dep]
    geo = geo if prov == "Todas" else geo[geo["provincia"] == prov]
    geo = geo if u == "Todos" else geo[geo["ubigeo"] == u]
    sin_filtro = clas == "Todas" and dep == "Todos" and u == "Todos"
    partes = [x for x in [None if clas == "Todas" else f"clasificación {clas}", None if dep == "Todos" else nombre_depto(dep),
                          None if prov == "Todas" else prov.title(), None if u == "Todos" else nombre[u]] if x]
    return {"anio": anio, "clasificacion": clas, "departamento": dep, "provincia": prov, "distrito": dist,
            "ubigeo": None if u == "Todos" else u,
            "ubigeos": d["ubigeo"], "ubigeos_geo": geo["ubigeo"], "sin_filtro": sin_filtro,
            "texto": " · ".join(partes) or "Perú, todas las municipalidades", "n": len(d)}


# ── Estilo de los gráficos (plotly) ──────────────────────────────────────────
def estilo(fig: go.Figure, alto: int = 330, eje_pct: bool = False, leyenda: bool = False) -> go.Figure:
    fig.update_layout(height=alto, margin=dict(l=8, r=8, t=8, b=8), paper_bgcolor=SUPERFICIE, plot_bgcolor=SUPERFICIE,
                      font=dict(family="sans-serif", size=13, color=TEXTO), hoverlabel=dict(bgcolor="white", font_size=13),
                      showlegend=leyenda, legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, title=None, bgcolor="rgba(0,0,0,0)", font=dict(color=TEXTO_2)),
                      bargap=0.35)
    fig.update_xaxes(showgrid=False, linecolor="#cfcfcf", tickfont=dict(color=TEXTO_2), title=None, fixedrange=True)
    fig.update_yaxes(gridcolor=REJILLA, zeroline=False, tickfont=dict(color=TEXTO_2), title=None, fixedrange=True,
                     ticksuffix=" %" if eje_pct else "", rangemode="tozero")
    return fig


def titulo_grafico(texto: str, nota: str = "") -> None:
    st.markdown(f"**{texto}**" + (f'<br><span class="nota">{nota}</span>' if nota else ""), unsafe_allow_html=True)


CLARO = "#b6d5f8"   # barras no elegidas (mismo azul, más claro)


def columnas(etiquetas, valores, textos, hover: str, customdata=None, colores=None, ref: float | None = None,
             ref_texto: str = "", alto: int = 330, eje_pct: bool = True, sufijo: str = "") -> go.Figure:
    """Columnas con su valor encima y, si se da, una línea de referencia rotulada en el margen derecho."""
    fig = go.Figure(go.Bar(x=list(etiquetas), y=list(valores), marker=dict(color=colores or AZUL, cornerradius=4),
                           text=list(textos), textposition="outside", textfont=dict(color=TEXTO), cliponaxis=False,
                           customdata=customdata, hovertemplate=hover))
    if ref is not None and not pd.isna(ref):
        fig.add_hline(y=ref, line=dict(color=TEXTO, width=1.5, dash="dash"), layer="below")
        fig.add_annotation(xref="paper", x=1, y=ref, xanchor="left", xshift=6, showarrow=False, align="left",
                           text=ref_texto, font=dict(color=TEXTO, size=11))
    estilo(fig, alto=alto, eje_pct=eje_pct)
    if sufijo:
        fig.update_yaxes(ticksuffix=sufijo)
    fig.update_layout(margin=dict(r=86 if ref is not None else 8))
    return fig


def corto(g: str) -> str:
    return {"Sin clasificación": "Sin clas.", "Sí": "Con meta", "No": "Sin meta"}.get(g, g)


def aud(nombre: str) -> pd.DataFrame:
    """Una tabla del modelo de auditoría de Gold (aud_dim_* / aud_fact_*)."""
    return _leer(nombre, version())

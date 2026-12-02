"""
Railroads, geography and colonial borders in Africa, 1880-1960.
Interactive companion map for the PS 818 replication poster.

Run locally:   streamlit run app.py
Layers come from ./data/ (built by prepare_data.py).
"""

import json
from pathlib import Path

import folium
import streamlit as st
from branca.element import MacroElement, Template
from streamlit_folium import st_folium

st.set_page_config(
    page_title="Railroads and Colonial Borders in Africa",
    layout="wide",
    initial_sidebar_state="auto",   # open on computers, collapsed on phones
)
SIDEBAR_PX = 200   # fixed, narrowest width Streamlit allows; users cannot drag it wider
st.markdown(
    "<style>"
    # fixed narrow layer panel; the drag-to-resize handle is removed
    f"section[data-testid='stSidebar']{{width:{SIDEBAR_PX}px !important;min-width:{SIDEBAR_PX}px !important;"
    f"max-width:{SIDEBAR_PX}px !important;}}"
    "div:has(> [data-testid='stSidebarResizeHandle']),[data-testid='stSidebarResizeHandle']{display:none !important;}"
    "[data-testid='stSidebarContent']{padding:0 !important;}"
    "[data-testid='stSidebarUserContent']{padding:0.25rem 0.75rem 1rem 0.75rem !important;}"
    "[data-testid='stSidebarHeader']{padding:0.6rem 0.8rem 0 0.8rem !important;height:auto !important;}"
    # swatch and checkbox stay on one row, also on phones (Streamlit would stack them)
    "section[data-testid='stSidebar'] [data-testid='stHorizontalBlock']{flex-wrap:nowrap !important;gap:0.45rem !important;}"
    "section[data-testid='stSidebar'] [data-testid='stColumn']{min-width:0 !important;}"
    "section[data-testid='stSidebar'] [data-testid='stColumn']:first-child{flex:0 0 24px !important;width:24px !important;}"
    "section[data-testid='stSidebar'] [data-testid='stVerticalBlock']{gap:0.15rem !important;}"
    "section[data-testid='stSidebar'] [data-testid='stCheckbox'] p{font-size:13px !important;line-height:1.25;white-space:normal !important;}"
    # show full layer names (Streamlit cuts long labels with "...")
    "section[data-testid='stSidebar'] [data-testid='stCheckbox'] [data-testid='stMarkdownContainer']"
    "{white-space:normal !important;overflow:visible !important;text-overflow:clip !important;}"
    "section[data-testid='stSidebar'] h4{font-size:15px !important;padding:0 0 0.2rem 0 !important;}"
    "section[data-testid='stSidebar'] .layer-group{font-size:12px;font-weight:700;color:#C5050C;"
    "text-transform:uppercase;letter-spacing:0.04em;margin:0.55rem 0 0.1rem 0;}"
    "div[data-testid='stSliderTickBar']{display:none;}"
    # on phones: smaller year labels so all time points fit under the axis
    "@media (max-width: 640px){.timepoint-label{font-size:8px !important;}}"
    "</style>",
    unsafe_allow_html=True,
)

DATA = Path(__file__).resolve().parent / "data"

# Time points on the year axis (the slider snaps to these): every 5 years, plus the
# colonial border snapshots (1887, 1902), the first mapped rail line (1890),
# the eve of WWI (1914) and the planned-line years (1916, 1922).
TIME_POINTS = [1880, 1885, 1887, 1890, 1895, 1900, 1902, 1905, 1910, 1914, 1916, 1920,
               1922, 1925, 1930, 1935, 1940, 1945, 1950, 1955, 1960]
YEAR_START = 1900
BORDER_SNAPSHOTS = (1887, 1895, 1902, 1960)

PERIODS = [   # (last year, label, colour)
    (1890, "Before 1891", "#D7301F"),
    (1900, "1891-1900", "#3F007D"),
    (1914, "1901-1914", "#6A51A3"),
    (1960, "1915-1960", "#9E9AC8"),
]   # rail in purples so it never reads as water (blue); pre-1891 in red so it stands out

SOURCES = (
    "Data: rail lines, planned lines and EMST network, Jedwab & Moradi (2016, REStat); "
    "precolonial states, colonial border snapshots, rivers, lakes, ports and ethnic groups, "
    "Paine, Qiu & Ricart-Huguet (2025, APSR) replication package; ethnic groups after Murdock (1959). "
    "Elevation contours from WorldClim 2.1 (Fick & Hijmans 2017; from SRTM), 2.5 arc-minutes, smoothed. "
    "South Africa's rail network and North Africa are not in the rail GIS data."
)


# --------------------------------------------------------------------------- data
@st.cache_data
def load(name):
    return json.loads((DATA / f"{name}.geojson").read_text())


def subset(fc, keep):
    return {"type": "FeatureCollection", "features": [f for f in fc["features"] if keep(f["properties"])]}


def period_colour(year_built):
    for last, _, colour in PERIODS:
        if year_built <= last:
            return colour
    return PERIODS[-1][2]


def border_snapshot(year):
    shown = [s for s in BORDER_SNAPSHOTS if s <= year]
    return shown[-1] if shown else None


# --------------------------------------------------------------------------- map furniture
class MapControl(MacroElement):
    """A small Leaflet control holding fixed HTML (title, north arrow)."""

    _template = Template(
        """
        {% macro script(this, kwargs) %}
        var ctl_{{ this.get_name() }} = L.control({position: "{{ this.position }}"});
        ctl_{{ this.get_name() }}.onAdd = function(map) {
            var div = L.DomUtil.create("div");
            div.innerHTML = {{ this.html|tojson }};
            return div;
        };
        ctl_{{ this.get_name() }}.addTo({{ this._parent.get_name() }});
        {% endmacro %}
        """
    )

    def __init__(self, html, position):
        super().__init__()
        self._name = "MapControl"
        self.html = html
        self.position = position


class FitAfrica(MacroElement):
    """Zoom to Sub-Saharan Africa once the map has its real size."""

    _template = Template(
        """
        {% macro script(this, kwargs) %}
        setTimeout(function() {
            {{ this._parent.get_name() }}.invalidateSize();
            {{ this._parent.get_name() }}.fitBounds([[-35, -18], [25, 52]]);
        }, 300);
        {% endmacro %}
        """
    )


class ZoomTopRight(MacroElement):
    _template = Template(
        """
        {% macro script(this, kwargs) %}
        L.control.zoom({position: "topright"}).addTo({{ this._parent.get_name() }});
        {% endmacro %}
        """
    )


NORTH_ARROW = """
<div style="background:rgba(255,255,255,0.9);padding:4px 7px;border-radius:4px;
            box-shadow:0 1px 4px rgba(0,0,0,0.3);text-align:center;font:bold 14px sans-serif;">
  N<br>
  <svg width="22" height="30" viewBox="0 0 22 30">
    <polygon points="11,0 21,28 11,21 1,28" fill="#222"/>
    <polygon points="11,0 11,21 1,28" fill="#888"/>
  </svg>
</div>
"""


def title_html(year, snapshot):
    border_txt = "none yet (before 1887)" if snapshot is None else (
        "national borders, 1960" if snapshot == 1960 else f"colonial borders as of {snapshot}")
    return f"""
    <div class="map-title" style="background:rgba(255,255,255,0.92);padding:6px 10px;border-radius:4px;
                box-shadow:0 1px 4px rgba(0,0,0,0.3);font-family:sans-serif;">
      <div class="map-title-main" style="font-size:16px;font-weight:bold;">Railroads and colonial borders in Africa, {year}</div>
      <div class="map-title-sub" style="font-size:12px;color:#444;">Borders shown: {border_txt}</div>
    </div>
    """


# --------------------------------------------------------------------------- left-side legend / layer index
LAYERS = {
    "Railroads": [
        ("rail", "Railroads built", dict(kind="line", colour="#54278F", width=4), True),
        ("placebo", "Planned, never built", dict(kind="dash", colour="#E6851E", width=3), False),
        ("emst", "EMST network", dict(kind="line", colour="#8C8C8C", width=2), False),
    ],
    "Water": [
        ("rivers_major", "Major rivers", dict(kind="line", colour="#1C6DB0", width=4), True),
        ("rivers_minor", "Other rivers", dict(kind="line", colour="#6BAED6", width=2), False),
        ("lakes", "Lakes", dict(kind="fill", colour="#9ECAE1", edge="#4A90C2"), True),
    ],
    "Terrain": [
        ("contours", "Elevation contours", dict(kind="line", colour="#A87A48", width=2), True),
    ],
    "Political": [
        ("borders", "Borders", dict(kind="line", colour="#222222", width=3), True),
        ("pcs", "Precolonial states", dict(kind="fill", colour="#E8D9B5", edge="#B89B5E"), True),
        ("ethnic", "Ethnic groups", dict(kind="dash", colour="#8C6D46", width=2), False),
    ],
    "Economy": [
        ("ports", "Ports", dict(kind="point", colour="#2E7D4F"), False),
    ],
}


def swatch(spec):
    # margins line each symbol up with the middle of its checkbox
    if spec["kind"] == "fill":
        return (f'<div style="margin-top:12px;width:22px;height:13px;background:{spec["colour"]};'
                f'border:1.5px solid {spec["edge"]};"></div>')
    if spec["kind"] == "point":
        return (f'<div style="margin:13px 0 0 5px;width:11px;height:11px;border-radius:50%;'
                f'background:{spec["colour"]};border:1.5px solid white;box-shadow:0 0 0 1px {spec["colour"]};"></div>')
    style = "dashed" if spec["kind"] == "dash" else "solid"
    top = 19 - spec["width"] // 2
    return f'<div style="margin-top:{top}px;width:22px;border-top:{spec["width"]}px {style} {spec["colour"]};"></div>'


with st.sidebar:
    st.markdown("#### Map layers")
    show = {}
    for group, layers in LAYERS.items():
        st.markdown(f'<div class="layer-group">{group}</div>', unsafe_allow_html=True)
        for key, label, spec, default in layers:
            c1, c2 = st.columns([1, 6], vertical_alignment="top")
            c1.markdown(swatch(spec), unsafe_allow_html=True)
            show[key] = c2.checkbox(label, value=default, key=f"layer_{key}")
            if key == "rail":
                st.markdown(
                    "".join(
                        f'<div style="display:flex;align-items:center;margin:0 0 1px 31px;font-size:12px;">'
                        f'<div style="width:18px;border-top:4px solid {c};margin-right:6px;"></div>{lab}</div>'
                        for _, lab, c in PERIODS
                    )
                    + '<div style="margin:1px 0 4px 31px;font-size:11px;color:#666;">Thick = built that year</div>',
                    unsafe_allow_html=True,
                )
            if key == "contours":
                st.markdown(
                    '<div style="margin:0 0 6px 31px;font-size:11px;color:#666;line-height:1.35;">'
                    'Thin = every 500 m<br>Thick = every 1,000 m</div>',
                    unsafe_allow_html=True,
                )

    st.divider()
    st.caption("This website was built with Claude Opus 5.5 (Anthropic).")

# --------------------------------------------------------------------------- page layout: map on top, slider below
st.markdown("### Railroads, geography and colonial borders in Africa, 1880-1960")

with st.expander("How to use this map", expanded=True):
    st.markdown(
        """
1. **Pick a year** on the time axis **under the map**: click a year or slide the dot.
   Railroads appear in the year they were built, and the borders switch to the matching snapshot
   (1887, 1895, 1902 colonial partition; 1960 national borders).
2. **Turn layers on or off** in the **left panel** (railroads, planned lines, rivers, lakes, elevation contours,
   precolonial states, ethnic groups, ports). On a phone, tap **»** at the top left to open it
   and **«** to close it again.
3. **Hover over or tap** a line or area to see details (country, year built, length; river, lake or state name).
4. **Zoom** with the **+ / −** buttons or by scrolling, and **drag** the map to move around.
   **On a phone** the map is locked so you can scroll the page: turn on the **Unlock map** switch
   (floating at the bottom of the screen) to drag, pinch and tap it, and turn it off again to scroll.

**What to look for:** railroads built **before 1891 are red**. There is only one, in Mozambique,
so railroads came after the borders were drawn. Lines built in the selected year are drawn **thicker**.
"""
    )
# Phones only: the map is locked by default so swiping over it scrolls the page.
# The switch is hidden on computers, where the map always responds.
unlock = st.toggle("Unlock map (move and zoom)", value=False, key="map_unlock",
                   help="On a phone, turn this on to drag and pinch the map; turn it off to scroll the page again.")
st.markdown(
    "<style>@media (min-width: 641px){.st-key-map_unlock{display:none !important;}}"
    # on phones the switch floats at the bottom of the screen, so it can be flipped from anywhere on the page
    "@media (max-width: 640px){.st-key-map_unlock{position:fixed !important;bottom:18px;left:50%;"
    "transform:translateX(-50%);z-index:999990;width:auto !important;background:#FFFFFF;"
    "padding:6px 14px 2px 14px;border-radius:22px;border:1.5px solid #C5050C;"
    "box-shadow:0 2px 8px rgba(0,0,0,0.25);white-space:nowrap;}"
    ".st-key-map_unlock p{font-size:14px !important;font-weight:600;color:#333333;}"
    # extra room at the bottom of the page so the floating switch never hides the last lines
    "[data-testid='stMainBlockContainer']{padding-bottom:90px !important;}}"
    + ("" if unlock else
       "@media (max-width: 640px){.st-key-map_box iframe{pointer-events:none !important;}}")
    + "</style>",
    unsafe_allow_html=True,
)
map_area = st.container(key="map_box")
year = st.select_slider("Year (click or slide to a time point)", options=TIME_POINTS, value=YEAR_START)
# labelled time points under the axis (the slider spaces its options evenly)
st.markdown(
    "<div style='display:flex;justify-content:space-between;margin:-18px 6px 10px 6px;'>"
    + "".join(
        f"<div style='display:flex;flex-direction:column;align-items:center;width:0;'>"
        f"<div style='width:1px;height:7px;background:{'#C5050C' if y == year else '#999'};'></div>"
        f"<div class='timepoint-label' style='font-size:11px;margin-top:2px;white-space:nowrap;"
        f"color:{'#C5050C' if y == year else '#555'};font-weight:{700 if y == year else 400};'>{y}</div></div>"
        for y in TIME_POINTS
    )
    + "</div>",
    unsafe_allow_html=True,
)
st.caption(
    "Border snapshots: 1887, 1895, 1902 (colonial partition) and 1960 (national borders). "
    "Planned lines appear in the year they were proposed."
)
st.caption(SOURCES)
st.caption(
    "Projection: Web Mercator (EPSG:3857) for display; the scale bar is correct at the latitude of the map "
    "centre. Basemap: Esri World Light Gray Canvas (Esri, HERE, Garmin, © OpenStreetMap contributors)."
)

# --------------------------------------------------------------------------- data for this year
rail_all = load("rail_built")
rail_now = subset(rail_all, lambda p: p["year_built"] <= year)
snapshot = border_snapshot(year)


# --------------------------------------------------------------------------- map
m = folium.Map(
    location=[-5, 17],
    zoom_start=4,
    min_zoom=3,
    zoom_snap=0.25,
    max_bounds=True,
    tiles=None,
    control_scale=True,          # scale bar (bottom left)
    zoom_control=False,
)
folium.TileLayer(   # free, no API key needed
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",
    attr="Tiles © Esri: Esri, HERE, Garmin, © OpenStreetMap contributors | Data: Jedwab & Moradi 2016; Paine, Qiu & Ricart-Huguet 2025",
    name="Basemap",
    max_zoom=16,
).add_to(m)
m.add_child(FitAfrica())
m.get_root().header.add_child(folium.Element(
    "<style>.leaflet-control-attribution{font-size:10px !important;line-height:1.3;}"
    ".leaflet-control-scale-line{font-size:11px;}"
    # small screens (phones): compact title so it does not run into the north arrow
    "@media (max-width: 600px){.map-title{max-width:220px;padding:4px 7px !important;}"
    ".map-title-main{font-size:12px !important;}.map-title-sub{font-size:10px !important;}"
    ".leaflet-control-attribution{font-size:8px !important;}}</style>"
))

# contours first (under everything), then polygons, then lines, then points
if show["contours"]:
    folium.GeoJson(
        load("elevation_contours"),
        style_function=lambda f: {"color": "#A87A48" if f["properties"]["index"] else "#C29A6B",
                                  "weight": 1.6 if f["properties"]["index"] else 0.8, "opacity": 0.9},
        tooltip=folium.GeoJsonTooltip(["label"], aliases=["Elevation"]),
    ).add_to(m)

if show["pcs"]:
    folium.GeoJson(
        load("pcs"),
        style_function=lambda f: {"fillColor": "#E8D9B5", "color": "#B89B5E", "weight": 1, "fillOpacity": 0.65},
        tooltip=folium.GeoJsonTooltip(["name"], aliases=["Precolonial state"]),
    ).add_to(m)

if show["lakes"]:
    for name in ("lakes_major", "lakes_minor"):
        folium.GeoJson(
            load(name),
            style_function=lambda f: {"fillColor": "#9ECAE1", "color": "#4A90C2", "weight": 0.8, "fillOpacity": 0.9},
            tooltip=folium.GeoJsonTooltip(["name"], aliases=["Lake"]),
        ).add_to(m)

if show["rivers_minor"]:
    folium.GeoJson(
        load("rivers_minor"),
        style_function=lambda f: {"color": "#6BAED6", "weight": 1.2},
        tooltip=folium.GeoJsonTooltip(["name"], aliases=["River"]),
    ).add_to(m)

if show["rivers_major"]:
    folium.GeoJson(
        load("rivers_major"),
        style_function=lambda f: {"color": "#1C6DB0", "weight": 2.5},
        tooltip=folium.GeoJsonTooltip(["name"], aliases=["Major river"]),
    ).add_to(m)

if show["ethnic"]:
    folium.GeoJson(
        load("ethnic_boundaries"),
        style_function=lambda f: {"color": "#8C6D46", "weight": 0.8, "dashArray": "4 3"},
    ).add_to(m)

if show["borders"] and snapshot is not None:
    folium.GeoJson(
        subset(load("borders_by_year"), lambda p: p["snapshot"] == snapshot),
        style_function=lambda f: {"color": "#222222", "weight": 1.6},
    ).add_to(m)

if show["placebo"]:
    planned = subset(load("rail_placebo"), lambda p: p["placebo_year"] <= year)
    if planned["features"]:
        folium.GeoJson(
            planned,
            style_function=lambda f: {"color": "#E6851E", "weight": 2.2, "dashArray": "6 4"},
            tooltip=folium.GeoJsonTooltip(["placebo_year"], aliases=["Planned in"]),
        ).add_to(m)

if show["emst"]:
    folium.GeoJson(load("emst_lines"), style_function=lambda f: {"color": "#8C8C8C", "weight": 1.5}).add_to(m)
    for f in load("emst_nodes")["features"]:
        lon, lat = f["geometry"]["coordinates"][:2]
        folium.CircleMarker([lat, lon], radius=2.5, color="#333", fill=True, fill_opacity=1, weight=0).add_to(m)

if show["rail"] and rail_now["features"]:
    folium.GeoJson(
        rail_now,
        style_function=lambda f: {
            "color": period_colour(f["properties"]["year_built"]),
            "weight": 6 if f["properties"]["year_built"] == year else 3,
        },
        tooltip=folium.GeoJsonTooltip(
            ["country", "year_built", "length_km"], aliases=["Country", "Built", "Length (km)"]
        ),
    ).add_to(m)

if show["ports"]:
    for f in load("ports")["features"]:
        lon, lat = f["geometry"]["coordinates"][:2]
        p = f["properties"]
        tip = p["name"] + (" (natural harbor)" if p.get("natural_harbor") == 1 else "")
        folium.CircleMarker(
            [lat, lon], radius=4, color="white", weight=1, fill=True, fill_color="#2E7D4F", fill_opacity=1, tooltip=tip
        ).add_to(m)

m.add_child(MapControl(title_html(year, snapshot), "topleft"))
m.add_child(MapControl(NORTH_ARROW, "topright"))
m.add_child(ZoomTopRight())

with map_area:
    st_folium(m, height=740, use_container_width=True, returned_objects=[], key="africa_map")

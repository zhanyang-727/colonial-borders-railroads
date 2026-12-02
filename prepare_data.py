"""
Build the GeoJSON layers used by app.py.

Run once from the `rail_map_app` folder (needs geopandas + pyogrio):
    python prepare_data.py

Reads the original files from the replication project and writes
simplified, WGS84 (EPSG:4326) GeoJSON files into ./data/.
The app itself only needs the files in ./data/.
"""

from pathlib import Path
import warnings

import geopandas as gpd
import pandas as pd

warnings.filterwarnings("ignore")

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent                                   # "replication project"
SHP = PROJECT / "AfricanBordersReplication" / "Shapefiles"
JM = PROJECT / "railroad datset" / "Replication_Files_Jedwab_Moradi" / "GIS_Files_for_Africa" / "Railroads"
OUT = HERE / "data"
OUT.mkdir(exist_ok=True)

SIMPLIFY = 0.01        # degrees (~1 km); enough for a continental map


def read(path, crs_override=False):
    g = gpd.read_file(path)
    if crs_override or g.crs is None:
        g = g.set_crs(4326, allow_override=True)   # MapInfo .TAB: "unnamed" lon/lat
    return g.to_crs(4326)


def save(g, name, tol=SIMPLIFY, keep=()):
    g = g[[c for c in keep if c in g.columns] + ["geometry"]].copy()
    g["geometry"] = g.geometry.simplify(tol, preserve_topology=True)
    g = g[~g.geometry.is_empty & g.geometry.notna()]
    path = OUT / f"{name}.geojson"
    g.to_file(path, driver="GeoJSON", COORDINATE_PRECISION=4)
    print(f"{name:<18} {len(g):>5} features  {path.stat().st_size / 1e3:>8.0f} kB")


# ---------------------------------------------------------------- railroads
rail = read(JM / "Built" / "Railroads.TAB", crs_override=True)
rail["year_built"] = rail["year_built"].astype(int)
rail["length_km"] = rail["length_km"].round(1)
save(rail, "rail_built", keep=("country", "year_built", "length_km"))

placebo = read(JM / "Placebo" / "placebo_1916_1922.TAB", crs_override=True)
placebo["placebo_year"] = placebo["placebo_year"].astype(int)
placebo = placebo.dissolve(by="placebo_year").reset_index()
save(placebo, "rail_placebo", keep=("placebo_year",))

emst = read(JM / "EMST_Lines" / "EMST.TAB", crs_override=True)
save(emst, "emst_lines", tol=0)
nodes = read(JM / "EMST_Lines" / "nodes.TAB", crs_override=True)
save(nodes, "emst_nodes", tol=0)

# ---------------------------------------------------------------- water
major_rivers = read(SHP / "Rivers" / "top10rivers.shp")
save(major_rivers, "rivers_major", keep=("name",))

rivers = read(SHP / "Rivers" / "Africa_rivers.shp")
minor = rivers[~rivers["name"].isin(major_rivers["name"].dropna().unique())]
save(minor, "rivers_minor", keep=("name",))

major_lakes = read(SHP / "Lakes" / "top10lakes.shp").rename(columns={"NAME_OF_WA": "name"})
save(major_lakes, "lakes_major", tol=0.005, keep=("name",))

lakes = read(SHP / "Lakes" / "lakes_africa.shp").rename(columns={"NAME_OF_WA": "name"})
lakes = lakes[(lakes["SQKM"] >= 50) & ~lakes["name"].isin(major_lakes["name"])]
save(lakes, "lakes_minor", tol=0.005, keep=("name",))

# ---------------------------------------------------------------- precolonial states, ethnic groups
pcs = read(SHP / "Precolonial states" / "PCS.shp").rename(columns={"PCS": "name"})
pcs["geometry"] = pcs.geometry.make_valid()
save(pcs, "pcs", keep=("name",))

ethnic = read(SHP / "Murdock ethnic groups" / "borders_tribes.shp").rename(columns={"NAME": "name"})
ethnic["geometry"] = ethnic.geometry.make_valid().boundary
save(ethnic, "ethnic_boundaries", tol=0.02, keep=("name",))

# ---------------------------------------------------------------- borders over time
# The Figure 3 line files also contain the coastline; drop everything within ~8 km of it.
contour = read(SHP / "African base maps" / "Africa contour" / "Africa_contour_sinaiseparate.shp")
coast_zone = contour.geometry.make_valid().boundary.buffer(0.08).union_all()

snapshots = []
for year in (1887, 1895, 1902):
    lines = read(SHP / "Figure3" / f"Africa_{year}_lines.shp")
    lines["geometry"] = lines.geometry.difference(coast_zone)
    lines = lines[~lines.geometry.is_empty]
    lines = lines.dissolve().explode(index_parts=False)
    lines["snapshot"] = year
    snapshots.append(lines[["snapshot", "geometry"]])

modern = read(SHP / "African base maps" / "African land boundaries" / "Africa_landboundary.shp")
modern = modern.dissolve().explode(index_parts=False)
modern["snapshot"] = 1960
snapshots.append(modern[["snapshot", "geometry"]])

borders = gpd.GeoDataFrame(pd.concat(snapshots, ignore_index=True), crs=4326)
save(borders, "borders_by_year", keep=("snapshot",))

# ---------------------------------------------------------------- ports
ports = read(SHP / "FigureA2" / "ptcp_natharbors.shp").rename(columns={"NAME": "name"})
ports["natural_harbor"] = ports["natharbor"].astype(int)
save(ports, "ports", tol=0, keep=("name", "natural_harbor", "power"))

print("done ->", OUT)

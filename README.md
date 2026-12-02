# Interactive map: railroads, geography and colonial borders in Africa, 1880-1960

Companion app for the PS 818 poster. Left sidebar = layer index / legend (tick boxes, no drop-down).
Slider under the map = year axis with labelled time points (1880-1960); it snaps to those years.

## Files

| File | What it does |
|---|---|
| `app.py` | The Streamlit app (folium map) |
| `data/*.geojson` | Map layers, already built (2.4 MB) |
| `prepare_data.py` | Rebuilds `data/` from the replication files (needs `geopandas`); only rerun if the source data change |
| `requirements.txt` | Packages the app needs |

## Run on your Mac

```bash
cd "replication project/rail_map_app"
pip install -r requirements.txt
streamlit run app.py
```

## Put it online (for the QR code)

1. Make a GitHub repository (public) and upload this folder's contents: `app.py`, `requirements.txt`, `data/`, and the hidden `.streamlit/` folder (UW–Madison colour theme; on a Mac press Cmd+Shift+. in Finder to see it).
2. Go to https://share.streamlit.io, sign in with GitHub, click **Create app**, pick the repository, main file `app.py`, and choose a short app URL.
3. Copy the app URL (e.g. `https://africa-rail-borders.streamlit.app`).
4. In `../poster_draft/poster_draft.tex`, replace the URL in `\newcommand{\appurl}{...}` and recompile. The QR code is generated from that URL automatically.
5. Scan the printed QR code with a phone to test it before printing.

Free Streamlit apps go to sleep after a few days without visits; open the link the day before the poster session so it is awake.

## Colours

App theme uses the UW–Madison digital palette (`.streamlit/config.toml`): Badger Red #C5050C, Light Gray #F7F7F7, Text Dark Gray #333333. Map data keep cartographic conventions (water blue, rail purple, pre-1891 rail red).

## Map elements and layers

- Basemap: Esri World Light Gray Canvas (free, no API key).
- **Title** (with the selected year), **legend** (left sidebar), **scale bar** (bottom left), **north arrow** (top right), **sources** (attribution line and captions), **projection** note (Web Mercator display).
- Railroads (Jedwab & Moradi 2016): coloured by construction period; lines built in the selected year are drawn thicker. Purple ramp so rail is never confused with water; pre-1891 in red.
- Planned lines (proposed 1916/1922, never built) appear from the year they were proposed.
- EMST straight-line network and nodes (colonial capitals and ports).
- Major rivers, other rivers, lakes.
- Borders over time: colonial snapshots 1887, 1895, 1902 (Paine, Qiu & Ricart-Huguet 2025, Figure 3 files, coastline removed) and 1960 national borders.
- Precolonial states, Murdock ethnic group boundaries, ports and natural harbors.

Not in the rail GIS data: South Africa's network and North Africa.

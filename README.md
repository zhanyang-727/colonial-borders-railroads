# Railroads and Colonial Borders in Africa, 1880–1960

An interactive map that shows how Africa's colonial borders and railroad network took shape between 1880 and 1960, alongside the rivers, lakes, precolonial states and ethnic groups that colonial powers drew borders around.

**Live map:** https://colonial-borders-railroads.streamlit.app
---

## The project

Paine, Qiu & Ricart-Huguet (2025, *American Political Science Review*), "Endogenous Colonial Borders," argue that Africa's colonial borders were not drawn arbitrarily: borders often follow the edges of **precolonial states**. Grid cells on a precolonial state's frontier are more likely to contain a country border, and cells inside a precolonial state are less likely to.

We replicated the paper and extended it in two ways:

1. **Railroad covariates.** Could colonial railroads, rather than precolonial states, explain where borders fell? We added rail measures at the country level (Jedwab & Storeygard 2019) and the grid-cell level (Jedwab & Moradi 2016 GIS lines), including lines that were planned but never built.
2. **Sensitivity analysis.** How strong would an unobserved confounder have to be to erase the result? (Oster bounds, Cinelli & Hazlett contours, debiased machine learning.)

**What we found**

- The published estimates replicate exactly.
- Almost no rail existed before the partition: the mapped data contain a single 90 km line built before 1891, in Mozambique. Railroads came *after* the borders.
- Adding any rail measure moves the precolonial-state estimates by less than 0.01.

This map lets you see the timing argument directly: move the year forward and watch the borders settle before the railroads arrive.

## Using the map

1. **Pick a year** on the time axis under the map (1880–1960). Rail lines appear in the year they were built, and borders switch to the matching snapshot.
2. **Turn layers on or off** in the left panel. On a phone, tap **»** to open it.
3. **Hover or tap** a feature for details (country, year built, length; river, lake or state name).
4. **Zoom and pan** with + / −, scrolling or pinching, and dragging.

## Layers

| Layer | What it shows | Source |
|---|---|---|
| Railroads built | Lines built 1890–1960, coloured by period (red = before 1891) | Jedwab & Moradi (2016) |
| Planned lines | Lines proposed in 1916 or 1922 but never built | Jedwab & Moradi (2016) |
| EMST network | Straight-line network linking colonial capitals and ports | Jedwab & Moradi (2016) |
| Borders over time | Colonial partition in 1887, 1895, 1902; national borders in 1960 | Paine, Qiu & Ricart-Huguet (2025) |
| Precolonial states | Territories of precolonial states | Paine, Qiu & Ricart-Huguet (2025) |
| Rivers and lakes | Major (top 10) and other rivers; lakes over 50 km² | Paine, Qiu & Ricart-Huguet (2025) |
| Ethnic groups | Ethnic group boundaries | Murdock (1959), via Paine, Qiu & Ricart-Huguet (2025) |
| Ports | Ports and natural harbors | Paine, Qiu & Ricart-Huguet (2025) |

**Coverage notes.** The rail GIS data do not include South Africa's network or North Africa. Colonial border snapshots come from the paper's Figure 3 files, with coastline segments removed so only land borders are drawn.

## Map conventions

Title with the selected year, legend (left panel), scale bar, north arrow, and source attribution are shown on the map. Display projection is Web Mercator (EPSG:3857), so the scale bar is accurate at the latitude of the map centre. Basemap: Esri World Light Gray Canvas. Colours follow the University of Wisconsin–Madison palette; rail is drawn in purple so it is never confused with water.

## Run it locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Repository contents

| File | Purpose |
|---|---|
| `app.py` | The Streamlit app (folium map, layer panel, time axis) |
| `data/` | Map layers as simplified GeoJSON (WGS84) |
| `prepare_data.py` | Rebuilds `data/` from the original replication files (needs `geopandas`) |
| `requirements.txt` | Python packages |
| `.streamlit/config.toml` | UW–Madison colour theme |

## References

- Paine, J., Qiu, X., & Ricart-Huguet, J. (2025). Endogenous Colonial Borders: Precolonial States and Geography in the Partition of Africa. *American Political Science Review*, 119(1).
- Jedwab, R., & Moradi, A. (2016). The Permanent Effects of Transportation Revolutions in Poor Countries: Evidence from Africa. *Review of Economics and Statistics*, 98(2).
- Jedwab, R., & Storeygard, A. (2019). Replication Data for: Economic and Political Factors in Infrastructure Investment: Evidence from Railroads and Roads in Africa 1960–2015. Harvard Dataverse. https://doi.org/10.7910/DVN/YMAE0J
- Murdock, G. P. (1959). *Africa: Its Peoples and Their Culture History*. McGraw-Hill.

The map layers are derived from these authors' published replication data; please cite the original sources when using them.

---

This website was built with Claude Opus 5.5 (Anthropic).
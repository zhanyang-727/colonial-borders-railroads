# Build the elevation-contour layer used by app.py (same contours as the poster map).
#
# Run once from the `rail_map_app` folder (needs R packages terra + sf):
#     Rscript make_contours.R
#
# Input : ../terrain data/wc2.1_2.5m_elev.zip  (WorldClim 2.1 elevation, 2.5 arc-min, from SRTM)
#         ../AfricanBordersReplication/Shapefiles/African base maps/African countries/*.shp  (land mask)
# Output: data/elevation_contours.geojson  (lines every 500 m; `level` in metres, `index` = 1 every 1,000 m)

suppressMessages({library(terra); library(sf)})
sf_use_s2(FALSE)

zip_path <- normalizePath("../terrain data/wc2.1_2.5m_elev.zip")
elev <- rast(paste0("/vsizip/", zip_path, "/wc2.1_2.5m_elev.tif"))
elev <- crop(elev, ext(-18.5, 52.5, -36, 38.5))

africa <- st_read("../AfricanBordersReplication/Shapefiles/African base maps/African countries/Africa_continent_countries.shp",
                  quiet = TRUE) |>
  st_make_valid() |> st_union()
elev <- mask(elev, vect(st_transform(st_sf(geometry = africa), crs(elev))))

# light smoothing (~25 km, as on the poster map) so the lines are not jagged
elev_s <- mask(focal(elev, w = 5, fun = mean, na.rm = TRUE, na.policy = "omit"), elev)

cont <- st_as_sf(as.contour(elev_s, levels = seq(500, 4500, 500)))
st_crs(cont) <- 4326
cont <- suppressWarnings(st_simplify(cont, dTolerance = 0.02, preserveTopology = TRUE))   # tolerance in degrees (~2 km)
cont$level <- as.integer(cont$level)
cont$index <- as.integer(cont$level %% 1000 == 0)
cont$label <- paste(format(cont$level, big.mark = ",", trim = TRUE), "m")

out <- "data/elevation_contours.geojson"
if (file.exists(out)) file.remove(out)
st_write(cont[, c("level", "index", "label")], out, driver = "GeoJSON",
         layer_options = "COORDINATE_PRECISION=3", quiet = TRUE)
cat(out, round(file.size(out) / 1e3), "kB,", nrow(cont), "features\n")

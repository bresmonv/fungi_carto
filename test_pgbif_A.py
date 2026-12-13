import folium
from folium.plugins import GroupedLayerControl

m= folium.Map(
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}",
    attr="Esri", name="Esri Topo")
print("baseline")
TAXON_KEY ="3K5TS"
folium.TileLayer(
    tiles=("https://api.gbif.org/v2/map/occurrence/density/{z}/{x}/{y}@2x.png"
           f"?srs=EPSG:3857&style=purpleYellow.point&basisOfRecord=HUMAN_OBSERVATION&taxonKey={TAXON_KEY}"),
    attr="GBIF",
    name="GBIF occurrences",
    overlay=True,
    opacity=0.8,
).add_to(m)
print("added")
folium.LayerControl().add_to(m)
m.save("gbif_map.html")

# maps.map(taxonKey = 2480498, style = "purpleYellow.point").plot()
# x=maps.map(taxonKey = "3K5TS", style = "purpleYellow.point", srs="EPSG:3857", format= "@2x.png")#.mvt
# print(x.response)
# print(x.path)


# import mapbox_vector_tile
# y=mapbox_vector_tile.decode(x.response.content)
# from vt2geojson.tools import vt_bytes_to_geojson

# features = vt_bytes_to_geojson(y,150,194,9)
# gdf = gpd.GeoDataFrame.from_features(features)



# folium.GeoJson(x).add_to(m)

# out.img
# x.plot()
# m.save("footprint.html")


# x.plot()
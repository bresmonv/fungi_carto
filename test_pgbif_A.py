import folium
from folium.plugins import GroupedLayerControl

m= folium.Map(
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}",
    attr="Esri", name="Esri Topo")
print("basemap")
# TAXON_KEY ="2480498"

def layer_gbif(layer_name,TAXON_KEY,style):
    return folium.TileLayer(
        tiles=("https://api.gbif.org/v2/map/occurrence/density/{z}/{x}/{y}@2x.png"
               f"?srs=EPSG:3857&style={style}&basisOfRecord=HUMAN_OBSERVATION&taxonKey={TAXON_KEY}"),
        attr="GBIF",
        name=layer_name,
        overlay=True,
        opacity=0.8,
    ).add_to(m)


# Layer A: Arbuscular mycorrhiza
layer_arb = folium.FeatureGroup(name="Arbuscular Mycorrhiza", overlay=True, show=True)
style_arb= "purpleHeat.point"

for cle in matching_arb:
    layer_gbif(cle, matching_arb.get(cle), style_arb).add_to(layer_arb)


layer_gbif(genus_key("Boletus"), matching_arb).add_to(layer_a)


layer_arb.add_to(m)
layer_b.add_to(m) 

folium.LayerControl(collapsed=False).add_to(m)   # controls the basemap
GroupedLayerControl(
    groups={"Taxa": [layer_arb, layer_b]},
    exclusive_groups=True,                        # radio buttons: A or B, not both
    collapsed=False,
).add_to(m)



m.save("fungi.html")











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
# -*- coding: utf-8 -*-
"""
Created on Sun Dec 6 11:31:57 2026

@author: Eli Desnyder, Chloé Bres
This code aims to represents the main fungal symbiosis and display them on an interactive map
"""

# %% LIBRAIRIES

# Librairies for importing FUNGuild data
import requests
import json


# Librairy for importing gbif data
from pygbif import species

# Librairy for data manipulation
import pandas as pd

# Librairies for creating Maps
import folium
from folium.plugins import GroupedLayerControl


# %% IMPORT FUNGUILD DATA ----------------------------------------------------------------------------------------------------

url = 'http://www.stbates.org/funguild_db_2.php'

print('Connecting with FUNGuild database ...')

db_url = requests.get(url)
#db_url = db_url.content.decode('utf-8').split('\n')[6].strip('[').strip(']</body>').replace('} , {', '} \n {').split('\n')
db_url = db_url.content.decode('utf-8')
db_url = db_url.split('\n')[6].strip('</body>')
db_url = json.loads(db_url)
db = []

for record in db_url:
    # current_record = json.loads(record)
    current_record = record
    # needs to be int for sorting later
    current_record['taxonomicLevel'] = int(current_record['taxonomicLevel'])
    if current_record['taxonomicLevel'] == 20: # If species level
        current_record['taxon'] = current_record['taxon'].replace(' ', '_')
    try:
        current_record['trophicMode'] = current_record['TrophicMode']
    except KeyError:
        pass
    try:
        current_record['growthForm'] = current_record['growthMorphology']
    except KeyError:
        pass
    db.append(current_record)

# Preparing the database for keyword search
f_database = []
lookup_terms = ['taxon','taxonomicLevel','trophicMode','guild','growthForm','trait','confidenceRanking','notes','citationSource']
for item in db:
    current_rec = []
    for term in lookup_terms:
        try:
            current_rec.append(item[term])
        except KeyError:
            print(item['taxon'])
            print(term)
    f_database.append(current_rec)

funguild_header = "Taxon\tTaxon Level\tTrophic Mode\tGuild\tGrowth Morphology\tTrait\tConfidence Ranking\tNotes\tCitation/Source"
funguild_header = funguild_header.split('\t')

total_length = len(f_database) #length of the database

p = range(1,11)

way_points = [int(total_length*(x/10.0)) for x in p]

# %% MOVING TO A PD.DATAFRAME ----------------------------------------------------------------------------------------------

FUNguild = pd.DataFrame(db)

# We choose to keep only Symbiotrophs
df_symbio = FUNguild.where(FUNguild['trophicMode'].str.contains('Symbiotroph')).dropna()
df_symbio = df_symbio.drop(columns = ['guid', 'mbNumber', 'confidenceRanking', 'growthForm', 'trait', 'notes', 'citationSource'])

# %% SEARCHING FOR 1 SPECIFIC TAXONOMIC LEVEL -------------------------------------------------------------------------------

def research_taxoLevel(taxoLevel):
    # grouped = df_symbio.groupby('taxonomicLevel')
    # grouped.filter(lambda x: x['taxonomicLevel']==taxoLevel)
    return df_symbio.where(df_symbio['taxonomicLevel']==taxoLevel).dropna()

# We decide to stay at the Families taxonomic level
symbio_families = research_taxoLevel(9)



# %% FUNCTION TO MATCH TAXON NAMES TO 2 DIFFERENTS KEYS -------------------------------------------------------------------------

# COL key is the new consensual code for taxonomic names
# Unused function
# def COL(taxon):
    # return species.name_backbone(scientificName=taxon, kingdom="Fungi")['usage']['key']


# However this taxonomic code is too early to have enough data to work with
# so we went back to older version of the taxonomic code

# This function takes a taxonomic name - as a string - and return and int with the code
def usage(taxon):
    return species.name_usage(name= taxon, rank="FAMILY")['results'][0]['key']

# %% GROUP BY ECOLOGICAL GUILD ----------------------------------------------------------------------------------------------

# We create dataframes containing only 1 type of guild.
# We decided to focus only on 4 guildes (ectomycorrhizal, lichenized, arbuscular and endophyte)


arbuscular = symbio_families.where(symbio_families['guild'].str.contains('Arbuscular')).dropna()
ectomycorrhizal = symbio_families.where(symbio_families['guild'].str.contains('Ectomycorrhizal')).dropna()
endophyte = symbio_families.where(symbio_families['guild'].str.contains('Endophyte')).dropna()
lichenized = symbio_families.where(symbio_families['guild'].str.contains('Lichenized')).dropna()


# %% MATCHING TAXONOMIC KEY FOR ARBUSCULAR MYCORRHIZAL

matching_arb = dict()
for fam in arbuscular.index:
    print(fam)
    name = arbuscular['taxon'][fam]
    matching_arb[name] = usage(name)

# %% MATCHING TAXONOMIC KEY FOR ECTOMYCORRHIZAL

matching_ect = dict()
for fam in ectomycorrhizal.index:
    print(fam)
    name = ectomycorrhizal['taxon'][fam]
    matching_ect[name] = usage(name)


# %% MATCHING TAXONOMIC KEY FOR ENDOPHYTE

matching_end = dict()
for fam in endophyte.index:
    print(fam)
    name = endophyte['taxon'][fam]
    matching_end[name] = usage(name)

# %% MATCHING TAXONOMIC KEY FOR LICHENIZED

matching_lic = dict()
for fam in lichenized.index:
    print(fam)
    name = lichenized['taxon'][fam]
    matching_lic[name] = usage(name)




# %% MAP CREATION ----------------------------------------------------------------------------------------------
#1. Creation of a basemap
m = folium.Map(location = [30, 10], zoom_start=3, tiles = None)
folium.TileLayer(
    tiles = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}",
    attr = "Esri", 
    name = "OBSERVATIONS OF FUNGAL SYMBIOTROPH SPECIES",
).add_to(m)

#2. Definition of layer_gbif 
def layer_gbif (layer_name, TAXON_KEY, style, temp_layer) : #function to add a layer
    # Income = 4 parameters : 
            # layer_name = name of the layer
            # TAXON_KEY = Code referencing the taxon of interest
            # style = color of the layer
            # temp_layer = name of the group layer of the ecological guild

    return folium.TileLayer(
        tiles = ("https://api.gbif.org/v2/map/occurrence/density/{z}/{x}/{y}@2x.png" #Link to get GBIF layer to be visualized
               f"?srs=EPSG:3857&bin=hex&style={style}&taxonKey={TAXON_KEY}"), 
               # Parameters :
               # Tile format  = @2x.png (raster format) 
               # srs = Spatial reference system EPSG:3857 (Web Mercartor, the one used for the basemap) 
               # bin = style of points (squares or hexagones)
        attr = "GBIF",
        name = layer_name,
        overlay = True,
        opacity = 0.5,
    ).add_to(temp_layer)


# 3. Add 4 main layers, one for each ecological guild

#       Layer A: Arbuscular mycorrhiza
layer_arb = folium.FeatureGroup(name="Arbuscular Mycorrhiza", overlay=True, show=True) # Creation of a group layer
style_arb = "purpleYellow-noborder.poly"

for cle in matching_arb:
    layer_gbif(cle, matching_arb.get(cle), style_arb, layer_arb) # Create a layer for each family and add it to the group layer
# cle = family
# matching_arb.get(cle) = Taxon reference of the family

layer_arb.add_to(m) # Add the group layer to the map

#        Layer B: Ectomycorrhiza
layer_ect = folium.FeatureGroup(name="Ectomycorrhiza", overlay=True, show=True)
style_ect = "iNaturalist.poly"

for cle in matching_ect:
    layer_gbif(cle, matching_ect.get(cle), style_ect, layer_ect)

layer_ect.add_to(m)


#        Layer C: Endophytes
layer_end = folium.FeatureGroup(name = "Endophytes", overlay = True, show = True)
style_end = "classic-noborder.poly"

for cle in matching_end:
    layer_gbif(cle, matching_end.get(cle), style_end,layer_end)

layer_end.add_to(m)


#       Layer D: Lichenized
layer_lic = folium.FeatureGroup(name="Lichenized", overlay = True, show = True)
style_lic = "green2-noborder.poly"

for cle in matching_lic:
    layer_gbif(cle, matching_lic.get(cle), style_lic,layer_lic)

layer_lic.add_to(m)


# Create an interactive monitor for each group layer
folium.LayerControl(collapsed = False).add_to(m)
GroupedLayerControl(
    groups = {"Ecological Guild": [layer_arb, layer_ect, layer_end, layer_lic]},
    exclusive_groups = True,                        
    collapsed = False,
).add_to(m)

#Save the map as an html file
m.save("fungi.html")
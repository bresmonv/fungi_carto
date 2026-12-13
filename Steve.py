# -*- coding: utf-8 -*-
"""
Created on Sun Dec 13 11:31:57 2026

@author: Eli Desnyder, Chloé Bres
"""

# %% Librairies


# import pygbif

from pygbif import species
from pygbif import occurrences as occ

import pandas as pd

import requests
import json

import csv

#maps libraries
import folium
from folium.plugins import GroupedLayerControl


# %% import FUNGuild data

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

#Preparing the database for keyword search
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

# %% Moving to a pd.dataframe

FUNguild = pd.DataFrame(db)

# keeping only Symbiotrophs
df_symbio = FUNguild.where(FUNguild['trophicMode'].str.contains('Symbiotroph')).dropna()
df_symbio = df_symbio.drop(columns = ['guid', 'mbNumber', 'confidenceRanking', 'growthForm', 'trait', 'notes', 'citationSource'])

# %% Searching for 1 specific taxonomic level

def research_taxoLevel(taxoLevel):
    # grouped = df_symbio.groupby('taxonomicLevel')
    # grouped.filter(lambda x: x['taxonomicLevel']==taxoLevel)
    return df_symbio.where(df_symbio['taxonomicLevel']==taxoLevel).dropna()

symbio_families = research_taxoLevel(9)

# %% Match using COL Extended Release (default)

# matching = symbio_families[['taxon']]
# matching['COL'] = '0'
# matching['COL'] = species.name_backbone(scientificName=matching['taxon'], kingdom="Fungi")['usage']['key']
# theorically should work but connection aborted



# %%

# for genus in matching.index:
    # print(genus)
    # matching['COL'][genus] = species.name_backbone(scientificName=matching['taxon'][genus], kingdom="Fungi")['usage']['key']

# %%
# matching.to_csv('matching_COL.csv', index_label='taxon')

# test = 10
# df_test = matching[0:int(test)]
# # df_test['COL'] = species.name_backbone(scientificName=df_test['taxon'], kingdom="Fungi")['usage']['key']

# for genus in df_test.index:
#     print(genus)
#     matching['COL'][genus] = species.name_backbone(scientificName=df_test['taxon'][genus], kingdom="Fungi")['usage']['key']
#     print(matching['COL'][genus])


# %% other test for matching

def COL(taxon):
    return species.name_backbone(scientificName=taxon, kingdom="Fungi")['usage']['key']

def usage(taxon):
    return species.name_usage(name= taxon, rank="FAMILY")['results'][0]['key']

# %% Group by ecological guild
# We create dataframes containing only 1 type of guild.
# We decided to focus only on 4 guildes (ectomycorrhizal, lichenized, arbuscular and endophyte)


arbuscular = symbio_families.where(symbio_families['guild'].str.contains('Arbuscular')).dropna()
ectomycorrhizal = symbio_families.where(symbio_families['guild'].str.contains('Ectomycorrhizal')).dropna()
endophyte = symbio_families.where(symbio_families['guild'].str.contains('Endophyte')).dropna()
lichenized = symbio_families.where(symbio_families['guild'].str.contains('Lichenized')).dropna()


# %% Matching COL key for Arbuscuar Mycorrhizal

matching_arb = dict()
for fam in arbuscular.index:
    print(fam)
    name = arbuscular['taxon'][fam]
    matching_arb[name] = usage(name)

# %% Matching COL key for Ectomycorrhizal

matching_ect = dict()
for fam in ectomycorrhizal.index:
    print(fam)
    name = ectomycorrhizal['taxon'][fam]
    matching_ect[name] = usage(name)

# %% Matching COL key for Endophyte

matching_end = dict()
for fam in endophyte.index:
    print(fam)
    name = endophyte['taxon'][fam]
    matching_end[name] = usage(name)

# %% Matching COL key for Lichenized

matching_lic = dict()
for fam in lichenized.index:
    print(fam)
    name = lichenized['taxon'][fam]
    matching_lic[name] = usage(name)

# %%


with open('matching_arb_pasCOL.csv', mode='w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(matching_arb.keys())  # Write header
    writer.writerow(matching_arb.values())  # Write values

with open('matching_ect_pasCOL.csv', mode='w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(matching_ect.keys())  # Write header
    writer.writerow(matching_ect.values())  # Write values

with open('matching_end_pasCOL.csv', mode='w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(matching_end.keys())  # Write header
    writer.writerow(matching_end.values())  # Write values

with open('matching_licp_asCOL.csv', mode='w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(matching_lic.keys())  # Write header
    writer.writerow(matching_lic.values())  # Write values


# %%

m = folium.Map(location=[48.1, -1.7], zoom_start=4, tiles=None)
folium.TileLayer(
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}",
    attr="Esri", name="Esri Topo",
).add_to(m)
print("basemap")

def layer_gbif(layer_name,TAXON_KEY,style, temp_layer):
    return folium.TileLayer(
        tiles=("https://api.gbif.org/v2/map/occurrence/density/{z}/{x}/{y}@2x.png"
               f"?srs=EPSG:3857&bin=hex&style={style}&basisOfRecord=HUMAN_OBSERVATION&taxonKey={TAXON_KEY}"),
        attr="GBIF",
        name=layer_name,
        overlay=True,
        opacity=0.5,
    ).add_to(temp_layer)


# Layer A: Arbuscular mycorrhiza
layer_arb = folium.FeatureGroup(name="Arbuscular Mycorrhiza", overlay=True, show=True)
style_arb = "purpleYellow-noborder.poly"

for cle in matching_arb:
    layer_gbif(cle, matching_arb.get(cle), style_arb,layer_arb)

layer_arb.add_to(m)

# Layer B: Ectomycorrhiza
layer_ect = folium.FeatureGroup(name="Ectomycorrhiza", overlay=True, show=True)
style_ect = "iNaturalist.poly"

for cle in matching_ect:
    layer_gbif(cle, matching_ect.get(cle), style_ect,layer_ect)

layer_ect.add_to(m)


# Layer C: Endophytes
layer_end = folium.FeatureGroup(name="Endophytes", overlay=True, show=True)
style_end = "classic-noborder.poly"

for cle in matching_end:
    layer_gbif(cle, matching_end.get(cle), style_end,layer_end)

layer_end.add_to(m)

# Layer D: Lichenized
layer_lic = folium.FeatureGroup(name="Lichenized", overlay=True, show=True)
style_lic = "green2-noborder.poly"

for cle in matching_lic:
    layer_gbif(cle, matching_lic.get(cle), style_lic,layer_lic)

layer_lic.add_to(m)



folium.LayerControl(collapsed=False).add_to(m)
GroupedLayerControl(
    groups={"Taxa": [layer_arb, layer_ect, layer_end, layer_lic]},
    exclusive_groups=True,                        
    collapsed=False,
).add_to(m)
m.save("fungi.html")
# %%

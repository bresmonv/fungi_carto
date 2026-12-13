# -*- coding: utf-8 -*-
"""
Created on Sun Dec 13 11:31:57 2026

@author: edes
"""

# %% Librairies


# import pygbif

from pygbif import species
from pygbif import occurrences as occ

import pandas as pd

import requests
import json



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

df_funguild = pd.DataFrame(db)

# keeping only Symbiotrophs
df_symbio = df_funguild.where(df_funguild['trophicMode'].str.contains('Symbiotroph')).dropna()


# %% Searching for 1 specific taxonomic level

def research_taxoLevel(taxoLevel):
    # grouped = df_symbio.groupby('taxonomicLevel')
    # grouped.filter(lambda x: x['taxonomicLevel']==taxoLevel)
    return df_symbio.where(df_symbio['taxonomicLevel']==taxoLevel).dropna()

df_symbio_genus = research_taxoLevel(13)

# %% Match using COL Extended Release (default)

matching = df_symbio_genus[['taxon']]
matching['COL'] = '0'
# matching['COL'] = species.name_backbone(scientificName=matching['taxon'], kingdom="Fungi")['usage']['key']
# theorically should work but connection aborted



# %%

for genus in matching.index:
    print(genus)
    matching['COL'][genus] = species.name_backbone(scientificName=matching['taxon'][genus], kingdom="Fungi")['usage']['key']

# %%
matching.to_csv('matching_COL.csv', index_label='taxon')

# test = len(matching)/10
# df_test = matching[0:int(test)]
# df_test['COL'] = species.name_backbone(scientificName=df_test['taxon'], kingdom="Fungi")['usage']['key']



# %% Group by ecological guild
# We create dataframes containing only 1 type of guild.
# We decided to focus only on 4 guildes (ectomycorrhizal, lichenized, arbuscular and endophyte)


ectomycorrhizal = df_symbio_genus.where(df_symbio_genus['guild'].str.contains('Ectomycorrhizal')).dropna()

lichenized = df_symbio_genus.where(df_symbio_genus['guild'].str.contains('Lichenized')).dropna()

arbuscular = df_symbio_genus.where(df_symbio_genus['guild'].str.contains('Arbuscular')).dropna()

endophyte = df_symbio_genus.where(df_symbio_genus['guild'].str.contains('Endophyte')).dropna()

#♦ Just another test
# df_symbio_genus = df_symbio_genus.groupby("guild")

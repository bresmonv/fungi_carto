# -*- coding: utf-8 -*-
"""
Created on Thu Dec 10 16:45:12 2026

@author: edes
"""

# %%

# from __future__ import print_function
# from __future__ import division
# #Import modules#################
# import argparse
# import os
# import timeit
# import sys
# import urllib
# from operator import itemgetter
# import csv

import requests
import json
# import numpy as np
import pandas as pd

# %%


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

# %%


df_funguild = pd.DataFrame(db)

# keeping only Symbiotrophs
df_symbio = df_funguild.where(df_funguild['trophicMode'].str.contains('Symbiotroph')).dropna()


# %% Searching for 1 specific taxonomic level

def research_taxoLevel(taxoLevel):
    # grouped = df_symbio.groupby('taxonomicLevel')
    # grouped.filter(lambda x: x['taxonomicLevel']==taxoLevel)
    return df_symbio.where(df_symbio['taxonomicLevel']==taxoLevel).dropna()

# %% Searching for a specific taxonomic name

def research_taxoName(taxoName):
    
    result = df_symbio.where(df_symbio['taxon'].str.contains(taxoName)).dropna()
    return result[['taxon', 'trophicMode', 'taxonomicLevel']]

# %%



# %% a faire

# retirer des colonnes
# dictionnaire entre les valeurs de taxonomicLevel et leur signification
# est-ce que research_taxoName marchde vraiment ?





















# %%

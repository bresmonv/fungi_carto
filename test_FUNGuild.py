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

# %%

url = 'http://www.stbates.org/funguild_db_2.php'
db_url = requests.get(url)
#db_url = db_url.content.decode('utf-8').split('\n')[6].strip('[').strip(']</body>').replace('} , {', '} \n {').split('\n')
db_url = db_url.content.decode('utf-8')
db_url = db_url.split('\n')[6].strip('</body>')
db_url = json.loads(db_url)
db = []


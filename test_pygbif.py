from pygbif import maps
out = maps.map(taxonKey = 2435098)
out.response
out.path
out.img
out.plot()

out = maps.map(taxonKey = 2480498, year = range(2008, 2011+1))
out.response
out.path
out.img
out.plot()


# srs
maps.map(taxonKey = 2480498, year = 2010, srs = "EPSG:3857")
# bin
maps.map(taxonKey = 212, year = 1998, bin = "hex",
   hexPerTile = 30, style = "classic-noborder.poly")
# style
maps.map(taxonKey = 2480498, style = "purpleYellow.point").plot()
# basisOfRecord
maps.map(taxonKey = 2480498, year = 2010,
  basisOfRecord = "HUMAN_OBSERVATION", bin = "hex", 
  hexPerTile = 500).plot()
maps.map(taxonKey = 2480498, year = 2010, 
  basisOfRecord = ["HUMAN_OBSERVATION", "LIVING_SPECIMEN"],
  hexPerTile = 500, bin = "hex").plot()


# map vector tiles, gives back raw bytes

from pygbif import maps
x = maps.map(taxonKey = 2480498, year = 2010,
  format = ".mvt")
x.response
x.path
x.img # None
import mapbox_vector_tile
mapbox_vector_tile.decode(x.response.content)

# c'est plus interactif pour moi, j'espère que on pourra le refaire marcher





# %% exemple pour le module caching

import pygbif

# caching is off by default
from pygbif import occurrences
%time z=occurrences.search(taxonKey = 3329049)
%time w=occurrences.search(taxonKey = 3329049)

# turn caching on
pygbif.caching(True)

%time z=occurrences.search(taxonKey = 3329049)
%time w=occurrences.search(taxonKey = 3329049)

# set a different backend
pygbif.caching(cache=True, backend="redis")
%time z=occurrences.search(taxonKey = 3329049)
%time w=occurrences.search(taxonKey = 3329049)

# set a different backend
pygbif.caching(cache=True, backend="mongodb")
%time z=occurrences.search(taxonKey = 3329049)
%time w=occurrences.search(taxonKey = 3329049)

# set path to a sqlite file
pygbif.caching(name = "some/path/my_file")

# %% emxemple pour le module 


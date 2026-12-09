# -*- coding: utf-8 -*-
"""Render extracted contours to PNG for visual verification."""
import json
from PIL import Image, ImageDraw

d = json.load(open('contours.json'))
W, H = 483, 528
im = Image.new('RGB', (W, H), (6, 113, 209))
dr = ImageDraw.Draw(im)
# loop1 = outer boundary -> fill white
dr.polygon(d[1]['pts'], fill=(255, 255, 255))
# loop0 = infield hole -> fill blue
dr.polygon(d[0]['pts'], fill=(6, 113, 209))
# loop2 = island -> fill blue
dr.polygon(d[2]['pts'], fill=(6, 113, 209))
# small loops: cones/markers -> fill light gray to spot them
for l in d[3:]:
    dr.polygon(l['pts'], fill=(255, 0, 0))
im.save('verify_contours.png')
print('saved verify_contours.png')

# also compute mask road area for comparison
import numpy as np
a = np.asarray(Image.open('image1.png').convert('RGB')).astype(int)
BG = np.array([6, 113, 209]); CY = np.array([6, 192, 209])
road = ~((np.abs(a - BG).max(axis=2) <= 40) | (np.abs(a - CY).max(axis=2) <= 40))
print('mask road px:', int(road.sum()))
print('loop1 - loop0 - loop2 - small =', 175349 - 47818 - 3326 - sum(l['area'] for l in d[3:]))

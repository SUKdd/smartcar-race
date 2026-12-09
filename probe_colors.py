# -*- coding: utf-8 -*-
from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
px = img.load()
print('diag line  (370,200):', px[370,200], px[369,200], px[371,200])
print('left board (343,300):', px[343,300], px[342,300], px[344,300])
print('right board(396,300):', px[396,300], px[395,300])
print('bottom brd (370,334):', px[370,334], px[370,335])
print('diag top   (396,172):', px[396,172], px[395,173])
print('diag bottom(342,260):', px[342,260], px[343,259])
print('dash line  (350,264):', px[350,264], px[360,264], px[374,264], px[387,264])
print('start line y264 full row:')
row = [(x, px[x,264]) for x in range(335,405)]
prev=None
for x,c in row:
    if c[0]<75 and c[1]<75 and c[2]<75:
        print('  black at', x)

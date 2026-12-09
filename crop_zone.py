# -*- coding: utf-8 -*-
from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
img.crop((100, 40, 380, 165)).resize((840, 375), Image.NEAREST).save("crop_zone_zoom.png")
img.crop((100, 40, 260, 165)).resize((640, 500), Image.NEAREST).save("crop_zone_left.png")
img.crop((220, 40, 380, 165)).resize((640, 500), Image.NEAREST).save("crop_zone_right.png")
print("saved")

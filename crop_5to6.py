# -*- coding: utf-8 -*-
from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
img.crop((80, 100, 260, 350)).resize((720, 1000), Image.NEAREST).save("crop_5to6.png")
print("saved")

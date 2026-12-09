# -*- coding: utf-8 -*-
from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
# 底部左半 / 右半，放大 2 倍
img.crop((0, 320, 250, 528)).resize((500, 416), Image.NEAREST).save("crop_bottom_left.png")
img.crop((233, 320, 483, 528)).resize((500, 416), Image.NEAREST).save("crop_bottom_right.png")
# 底部全景
img.crop((0, 320, 483, 528)).save("crop_bottom_full.png")
print("saved")

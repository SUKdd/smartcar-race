from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
# roundabout region x 80-380, y 300-480, 4x
img.crop((80,300,380,480)).resize((300*4,180*4), Image.LANCZOS).save(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/crop_ring_big.png")
# S-curve region x 60-420, y 400-528, 3x
img.crop((60,400,420,528)).resize((360*3,128*3), Image.LANCZOS).save(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/crop_s_big.png")
print("ok")

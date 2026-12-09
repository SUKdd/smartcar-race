from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
# garage region x 320-483, y 140-420, 4x
img.crop((320,140,483,420)).resize((163*4,280*4), Image.LANCZOS).save(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/crop_garage_big.png")
print("ok")

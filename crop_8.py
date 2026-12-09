from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
img.crop((380,395,475,455)).resize((95*6,60*6), Image.LANCZOS).save(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/mark_8b.png")
# also S-curve full: x 60-420, y 380-528 at 2.5x
img.crop((60,380,420,528)).resize((360*3,148*3), Image.LANCZOS).save(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/crop_s2.png")
print("ok")

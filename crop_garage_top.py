from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
img.crop((330,140,470,230)).resize((140*6,90*6), Image.LANCZOS).save(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/crop_garage_top.png")
# whole right side: x 320-483, y 60-240 at 3x to see the 2 -> zone corner
img.crop((320,60,483,240)).resize((163*3,180*3), Image.LANCZOS).save(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/crop_right_top.png")
print("ok")

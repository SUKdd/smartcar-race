from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png")
w, h = img.size
# bottom-right corner precise: garage + crosswalk
img.crop((int(w*0.60), int(h*0.78), w, h)).resize((int(w*0.40*4), int(h*0.22*4)), Image.LANCZOS).save(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/crop_garage2.png")
# full bottom strip to see S-curve + garage relation
img.crop((0, int(h*0.60), w, h)).resize((w*2, int(h*0.40*2)), Image.LANCZOS).save(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/crop_bottom.png")
print("ok")

from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png")
print("size:", img.size, img.mode)
w, h = img.size
# upscale 3x for better viewing
img.resize((w*3, h*3), Image.LANCZOS).save(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1_3x.png")
# crop bottom-right (garage + crosswalk area)
img.crop((int(w*0.55), int(h*0.72), w, h)).resize((int(w*0.45*3), int(h*0.28*3)), Image.LANCZOS).save(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/crop_garage.png")
# crop top (obstacle zone)
img.crop((0, 0, w, int(h*0.38))).resize((w*3, int(h*0.38*3)), Image.LANCZOS).save(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/crop_top.png")
# crop left (roundabout)
img.crop((0, int(h*0.25), int(w*0.5), int(h*0.75))).resize((int(w*0.5*3), int(h*0.5*3)), Image.LANCZOS).save(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/crop_ring.png")
print("done")

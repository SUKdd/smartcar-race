from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
px = img.load()
for name,(cx,cy) in {"2":(437,152),"1":(370,250),"6?":(241,378),"7?":(241,412)}.items():
    print(f"--- marker {name} around ({cx},{cy}) ---")
    for dy in range(-16,17,4):
        row=[]
        for dx in range(-16,17,4):
            p=px[cx+dx,cy+dy]
            row.append(f"({p[0]:3d},{p[1]:3d},{p[2]:3d})")
        print(" ".join(row))

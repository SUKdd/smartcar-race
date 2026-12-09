from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w,h=img.size; px=img.load()
def is_black(p): return p[0]<70 and p[1]<70 and p[2]<70
# black pixel columns for each y in 140-350 (x 320-450), excluding known vertical centerline x>420 and garage interior
for y in range(140,352,6):
    xs=[x for x in range(315,455) if is_black(px[x,y])]
    # group
    groups=[]; 
    for x in xs:
        if groups and x-groups[-1][-1]<=2: groups[-1].append(x)
        else: groups.append([x])
    gs=[(g[0],g[-1]) for g in groups]
    print(f"y={y}: {gs}")

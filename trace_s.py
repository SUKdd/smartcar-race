from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w,h=img.size; px=img.load()
def is_black(p): return p[0]<70 and p[1]<70 and p[2]<70
# for selected x columns, list black y-runs in bottom region (y>360)
for x in [30,60,90,120,150,180,210,241,270,300,330,360,390,420,440]:
    runs=[]; cur=None
    for y in range(360,h):
        t=is_black(px[x,y])
        if t and cur is None: cur=y
        if not t and cur is not None: runs.append((cur,y-1)); cur=None
    if cur is not None: runs.append((cur,h-1))
    runs=[r for r in runs if r[1]-r[0]>=2]
    print(f"x={x}: {runs}")
print()
# for selected y rows, list black x-runs in bottom region
for y in [350,380,400,420,440,460,480,500,515]:
    runs=[]; cur=None
    for x in range(0,470):
        t=is_black(px[x,y])
        if t and cur is None: cur=x
        if not t and cur is not None: runs.append((cur,x-1)); cur=None
    if cur is not None: runs.append((cur,469))
    runs=[r for r in runs if r[1]-r[0]>=2]
    print(f"y={y}: {runs}")

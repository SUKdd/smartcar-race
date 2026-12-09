from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w,h=img.size; px=img.load()
def is_white(p): return p[0]>235 and p[1]>235 and p[2]>235
def is_blue(p): return abs(p[0]-6)<28 and abs(p[1]-113)<28 and abs(p[2]-209)<28
def is_black(p): return p[0]<70 and p[1]<70 and p[2]<70
# scan each row y=30..150: find white runs (excluding cone blobs), report leftmost/rightmost white run edges
for y in range(30,152,4):
    runs=[]; cur=None
    for x in range(0,483):
        t=is_white(px[x,y])
        if t and cur is None: cur=x
        if not t and cur is not None:
            if x-cur>=3: runs.append((cur,x-1))
            cur=None
    if cur is not None: runs.append((cur,482))
    # merge runs separated by <=4px (anti-alias)
    merged=[]
    for r in runs:
        if merged and r[0]-merged[-1][1]<=5: merged[-1]=(merged[-1][0],r[1])
        else: merged.append(list(r) if isinstance(r,tuple) else r)
    print(f"y={y}: {[(a,b) for a,b in merged]}")

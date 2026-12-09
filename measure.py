from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w, h = img.size
px = img.load()
BLUE = (6,113,209)
def is_blue(p): return abs(p[0]-6)<25 and abs(p[1]-113)<25 and abs(p[2]-209)<25
def is_black(p): return p[0]<60 and p[1]<60 and p[2]<60
def is_white(p): return p[0]>240 and p[1]>240 and p[2]>240

def profile_row(y, x0=0, x1=None):
    x1 = x1 or w
    runs=[]; cur=None
    for x in range(x0,x1):
        p=px[x,y]
        t = 'B' if is_blue(p) else ('K' if is_black(p) else ('W' if is_white(p) else '?'))
        if t!=cur:
            runs.append((t,x)); cur=t
    return runs

def profile_col(x, y0=0, y1=None):
    y1 = y1 or h
    runs=[]; cur=None
    for y in range(y0,y1):
        p=px[x,y]
        t = 'B' if is_blue(p) else ('K' if is_black(p) else ('W' if is_white(p) else '?'))
        if t!=cur:
            runs.append((t,y)); cur=t
    return runs

def compress(runs):
    out=[]; 
    for i,(t,v) in enumerate(runs):
        nxt = runs[i+1][1] if i+1<len(runs) else None
        out.append(f"{t}@{v}" + (f"-{nxt-1}" if nxt else ""))
    return " ".join(out)

print("== ROW y=60 (top section, through obstacle zone) ==")
print(compress(profile_row(60)))
print("== ROW y=100 (top section) ==")
print(compress(profile_row(100)))
print("== ROW y=250 (right straight, garage level) ==")
print(compress(profile_row(250)))
print("== ROW y=385 (crosswalk level) ==")
print(compress(profile_row(385)))
print("== ROW y=460 (below 8, U-turn) ==")
print(compress(profile_row(460)))
print("== ROW y=500 (bottom U-turn) ==")
print(compress(profile_row(500)))
print("== COL x=430 (right straight centerline) ==")
print(compress(profile_col(430)))
print("== COL x=60 (left straight dashed) ==")
print(compress(profile_col(60)))
print("== COL x=150 (left mid) ==")
print(compress(profile_col(150)))
print("== COL x=241 (center) ==")
print(compress(profile_col(241)))
print("== COL x=300 (S-curve area) ==")
print(compress(profile_col(300)))
print("== COL x=370 (garage center x) ==")
print(compress(profile_col(370)))

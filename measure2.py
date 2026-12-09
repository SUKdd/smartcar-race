from PIL import Image
import math
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w, h = img.size
px = img.load()
S = 400.0/w  # cm per px horizontally
def is_blue(p): return abs(p[0]-6)<28 and abs(p[1]-113)<28 and abs(p[2]-209)<28
def is_black(p): return p[0]<70 and p[1]<70 and p[2]<70
def is_white(p): return p[0]>235 and p[1]>235 and p[2]>235

# --- 1. band widths: white runs crossing each straight ---
def white_runs_row(y):
    runs=[]; cur=None
    for x in range(w):
        t = is_white(px[x,y])
        if t and cur is None: cur=x
        if not t and cur is not None: runs.append((cur,x-1)); cur=None
    if cur is not None: runs.append((cur,w-1))
    return runs
def white_runs_col(x):
    runs=[]; cur=None
    for y in range(h):
        t = is_white(px[x,y])
        if t and cur is None: cur=y
        if not t and cur is not None: runs.append((cur,y-1)); cur=None
    if cur is not None: runs.append((cur,h-1))
    return runs

print("== right straight: white runs at y=300 (x390-470) ==")
print([r for r in white_runs_row(300) if r[1]>380 and r[0]<470])
print("== right straight at y=200 ==")
print([r for r in white_runs_row(200) if r[1]>380 and r[0]<470])
print("== left straight: white runs at y=300 (x0-120) ==")
print([r for r in white_runs_row(300) if r[0]<120])
print("== left straight at y=200 ==")
print([r for r in white_runs_row(200) if r[0]<120])
print("== left straight at y=420 ==")
print([r for r in white_runs_row(420) if r[0]<120])
print("== bottom S at y=500 x150-350 ==")
print([r for r in white_runs_row(500) if 100<r[0]<400])
print("== bottom U-turn: white runs at y=470 x380-470 ==")
print([r for r in white_runs_row(470) if r[1]>380])

# --- 2. roundabout black circle fit: black pixels in region, excluding left-straight dashes (x<100) and S-curve (y>440) ---
pts=[]
for y in range(300,470):
    for x in range(100,340):
        if is_black(px[x,y]): pts.append((x,y))
print("roundabout black px count:", len(pts))
# algebraic circle fit
def fit_circle(pts):
    n=len(pts); sx=sy=sxx=syy=sxy=0.0
    sxz=syz=sz=0.0
    for x,y in pts:
        z=x*x+y*y
        sx+=x; sy+=y; sz+=z
        sxx+=x*x; syy+=y*y; sxy+=x*y
        sxz+=x*z; syz+=y*z
    # solve for a,b,c in x^2+y^2 + a x + b y + c = 0  -> center=(-a/2,-b/2)
    import itertools
    # normal equations
    A=[[sxx,sxy,sx],[sxy,syy,sy],[sx,sy,n]]
    B=[-sxz,-syz,-sz]
    # gaussian elim
    M=[row[:]+[B[i]] for i,row in enumerate(A)]
    for i in range(3):
        p=max(range(i,3),key=lambda r:abs(M[r][i])); M[i],M[p]=M[p],M[i]
        for r in range(i+1,3):
            f=M[r][i]/M[i][i]
            for c in range(i,4): M[r][c]-=f*M[i][c]
    x3=[0]*3
    for i in (2,1,0):
        x3[i]=(M[i][3]-sum(M[i][c]*x3[c] for c in range(i+1,3)))/M[i][i]
    a,b,c=x3
    cx,cy=-a/2,-b/2
    r=math.sqrt(cx*cx+cy*cy-c)
    return cx,cy,r
if pts:
    cx,cy,r = fit_circle(pts)
    print(f"roundabout circle: center=({cx:.1f},{cy:.1f}) r={r:.1f}px -> cm: center=({cx*S:.1f},{cy*S:.1f}) r={r*S:.1f}cm")
    # residuals
    res=[abs(math.hypot(x-cx,y-cy)-r) for x,y in pts]
    res.sort()
    print(f"residual median={res[len(res)//2]:.1f}px p90={res[int(len(res)*0.9)]:.1f}px")

# --- 3. center island (blue disk inside ring): find blue pixels enclosed ---
# scan row through cy
row_y=int(cy)
runs=[]; cur=None
for x in range(100,340):
    t=is_blue(px[x,row_y])
    if t and cur is None: cur=x
    if not t and cur is not None: runs.append((cur,x-1)); cur=None
if cur is not None: runs.append((cur,339))
print(f"blue runs at y={row_y} (ring center row):", runs)

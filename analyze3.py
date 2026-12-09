from PIL import Image
import collections
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w, h = img.size
px = img.load()

# 1) marker circles: fill (216,232,247) light blue
marks = [(x,y) for y in range(h) for x in range(w) if abs(px[x,y][0]-216)<12 and abs(px[x,y][1]-232)<12 and abs(px[x,y][2]-247)<12]
# cluster into circles
mset = set(marks)
clusters = []
seen = set()
for p in marks:
    if p in seen: continue
    stack=[p]; comp=[]
    while stack:
        q=stack.pop()
        if q in seen or q not in mset: continue
        seen.add(q); comp.append(q)
        x,y=q
        for dx in (-2,0,2):
            for dy in (-2,0,2):
                stack.append((x+dx,y+dy))
    if len(comp)>50:
        xs=[c[0] for c in comp]; ys=[c[1] for c in comp]
        clusters.append((len(comp), sum(xs)/len(xs), sum(ys)/len(ys), min(xs),max(xs),min(ys),max(ys)))
clusters.sort(key=lambda c:(c[2],c[1]))
print("marker clusters (n, cx, cy, bbox):")
for c in clusters: print("  ", c)

# 2) cones in top zone: blue distinct from background. sample cone color from a known cone: top-left cone approx (150,55)
print("sample colors:", px[150,55], px[250,60], px[250,100], px[100,100], px[30,30])
# find cone-colored pixels in top zone y<140
cone_col = px[150,55]
print("cone color:", cone_col)
cones = [(x,y) for y in range(0,145) for x in range(w) if all(abs(px[x,y][i]-cone_col[i])<25 for i in range(3))]
cset=set(cones); seen=set(); cclusters=[]
for p in cones:
    if p in seen: continue
    stack=[p]; comp=[]
    while stack:
        q=stack.pop()
        if q in seen or q not in cset: continue
        seen.add(q); comp.append(q)
        x,y=q
        for dx in (-3,0,3):
            for dy in (-3,0,3):
                stack.append((x+dx,y+dy))
    if len(comp)>100:
        xs=[c[0] for c in comp]; ys=[c[1] for c in comp]
        cclusters.append((len(comp), sum(xs)/len(xs), sum(ys)/len(ys), min(xs),max(xs),min(ys),max(ys)))
cclusters.sort(key=lambda c:(c[2],c[1]))
print("cone clusters:")
for c in cclusters: print("  ", c)

# 3) obstacle zone white rounded rect bounds in top area
white = [(x,y) for y in range(0,145) for x in range(w) if px[x,y]==(255,255,255)]
xs=[p[0] for p in white]; ys=[p[1] for p in white]
print(f"top white zone bbox: x {min(xs)}-{max(xs)}, y {min(ys)}-{max(ys)}")

# 4) roundabout ring: white annulus around (cx~150? cy~300?) find ring center
# from crop_ring: ring center approx image x=150? Let's find blue circle enclosed by white ring in left area x<260, y 200-400
blues = [(x,y) for y in range(150,450) for x in range(0,280) if abs(px[x,y][0]-6)<20 and abs(px[x,y][1]-113)<20 and abs(px[x,y][2]-209)<20]
xs=[p[0] for p in blues]; ys=[p[1] for p in blues]
print(f"left-region blue (roundabout center+outside): x {min(xs)}-{max(xs)}, y {min(ys)}-{max(ys)}")
# the enclosed blue disk: find blue pixels with white all around within radius
# simpler: histogram of blue pixel x in y band 280-320 (through ring center row)
row = [x for x,y in blues if 295<y<305]
print("blue x at y~300:", min(row), max(row), collections.Counter(row).most_common(3))

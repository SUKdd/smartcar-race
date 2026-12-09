from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w,h = img.size
px = img.load()
def is_dark(p): return p[0]<90 and p[1]<90 and p[2]<90

dark = [[is_dark(px[x,y]) for x in range(w)] for y in range(h)]
seen = [[False]*w for _ in range(h)]
comps=[]
for y in range(h):
    for x in range(w):
        if dark[y][x] and not seen[y][x]:
            stack=[(x,y)]; comp=[]
            while stack:
                cx,cy=stack.pop()
                if cx<0 or cy<0 or cx>=w or cy>=h or seen[cy][cx] or not dark[cy][cx]: continue
                seen[cy][cx]=True; comp.append((cx,cy))
                for dx in (-1,0,1):
                    for dy in (-1,0,1):
                        stack.append((cx+dx,cy+dy))
            if len(comp)>=25:
                xs=[c[0] for c in comp]; ys=[c[1] for c in comp]
                bw=max(xs)-min(xs)+1; bh=max(ys)-min(ys)+1
                comps.append((len(comp), sum(xs)/len(xs), sum(ys)/len(ys), bw, bh))
comps.sort(key=lambda c:(c[2],c[1]))
print("dark components (n, cx, cy, bw, bh):")
for c in comps:
    tag = ""
    if c[3]<=16 and c[4]<=16: tag="<- digit/marker"
    print(f"  n={c[0]:5d} center=({c[1]:6.1f},{c[2]:6.1f}) box={c[3]}x{c[4]} {tag}")

from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w,h = img.size
px = img.load()
def is_fill(p): return abs(p[0]-187)<14 and abs(p[1]-224)<14 and abs(p[2]-227)<14

fill = [[is_fill(px[x,y]) for x in range(w)] for y in range(h)]
seen=[[False]*w for _ in range(h)]
comps=[]
for y in range(h):
    for x in range(w):
        if fill[y][x] and not seen[y][x]:
            stack=[(x,y)]; comp=[]
            while stack:
                cx,cy=stack.pop()
                if cx<0 or cy<0 or cx>=w or cy>=h or seen[cy][cx] or not fill[cy][cx]: continue
                seen[cy][cx]=True; comp.append((cx,cy))
                for dx in (-1,0,1):
                    for dy in (-1,0,1):
                        stack.append((cx+dx,cy+dy))
            if len(comp)>=150:
                xs=[c[0] for c in comp]; ys=[c[1] for c in comp]
                comps.append((len(comp), sum(xs)/len(comp), sum(ys)/len(comp), min(xs),max(xs),min(ys),max(ys)))
comps.sort(key=lambda c:(c[2],c[1]))
print("marker-fill components (n, cx, cy, bbox):")
for c in comps: print(f"  n={c[0]:4d} center=({c[1]:6.1f},{c[2]:6.1f}) bbox x{c[3]}-{c[4]} y{c[5]}-{c[6]}")

# cones: cone color - probe a cone. top-left cone approx (187,68)
print("cone probe:", [px[x,68] for x in (180,187,195)], [px[x,60] for x in (180,187,195)])

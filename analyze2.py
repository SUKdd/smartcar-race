from PIL import Image
import collections
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w, h = img.size
px = img.load()

# stricter cyan: garage outline turquoise
cyan = [(x,y) for y in range(h) for x in range(w) if px[x,y][0]<100 and px[x,y][1]>170 and px[x,y][2]>170]
# cluster: keep only points whose 5x5 neighborhood has >8 cyan pts
cset = set(cyan)
dense = [p for p in cyan if sum((p[0]+dx,p[1]+dy) in cset for dx in range(-3,4) for dy in range(-3,4))>10]
if dense:
    xs=[p[0] for p in dense]; ys=[p[1] for p in dense]
    print(f"garage cyan dense bbox: x {min(xs)}-{max(xs)} (w={max(xs)-min(xs)}), y {min(ys)}-{max(ys)} (h={max(ys)-min(ys)}), n={len(dense)}")
    # find rows/cols of the rectangle outline
    rowc = collections.Counter(ys); colc = collections.Counter(xs)
    print("top rows:", sorted([r for r,n in rowc.items() if n>30]))
    print("top cols:", sorted([c for c,n in colc.items() if n>30]))

# black pixels below 55% height (stripes zone)
black = [(x,y) for y in range(int(h*0.55),h) for x in range(w) if sum(px[x,y])<150]
colc = collections.Counter(x for x,y in black)
# columns with many black pixels in a narrow y band = stripes; find y-extent per column
cols = sorted(colc)
# group consecutive columns
groups=[]; cur=[cols[0]]
for c in cols[1:]:
    if c-cur[-1]<=2: cur.append(c)
    else: groups.append(cur); cur=[c]
groups.append(cur)
print("black column groups (bottom 45%):", [(g[0],g[-1]) for g in groups])
for g in groups:
    ys=[y for x,y in black if g[0]<=x<=g[-1]]
    print(f"  group x{g[0]}-{g[-1]}: y {min(ys)}-{max(ys)}")

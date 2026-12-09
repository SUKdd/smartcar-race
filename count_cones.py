from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w,h=img.size; px=img.load()
print("samples:", px[190,68], px[275,88], px[221,120], px[338,68], px[242,60], px[173,120], px[324,120])
# cone-colored: distinct from bg blue (6,113,209). find all such blobs in zone y<150
def is_cone(p):
    r,g,b=p
    # cone blue: brighter/different hue. sample-based: not white, not bg-blue, not marker fill, not black
    if r>235 and g>235 and b>235: return False
    if abs(r-6)<28 and abs(g-113)<28 and abs(b-209)<28: return False
    if abs(r-187)<20 and abs(g-224)<20 and abs(b-227)<20: return False
    if r<80 and g<80 and b<80: return False
    if r<140 and g>150 and b>150: return False  # cyan
    return b>150 and b>r+40
pts=[(x,y) for y in range(0,150) for x in range(w) if is_cone(px[x,y])]
pset=set(pts); seen=set(); blobs=[]
for p in pts:
    if p in seen: continue
    stack=[p]; comp=[]
    while stack:
        q=stack.pop()
        if q in seen or q not in pset: continue
        seen.add(q); comp.append(q)
        x,y=q
        for dx in (-2,0,2):
            for dy in (-2,0,2):
                stack.append((x+dx,y+dy))
    if len(comp)>=60:
        xs=[c[0] for c in comp]; ys=[c[1] for c in comp]
        blobs.append((len(comp), sum(xs)/len(comp), sum(ys)/len(comp), min(xs),max(xs),min(ys),max(ys)))
blobs.sort(key=lambda b:(b[2],b[1]))
print("cone-ish blobs (n, cx, cy, bbox):")
for b in blobs: print("  ", b)
img.crop((100,30,400,150)).resize((300*4,120*4), Image.LANCZOS).save(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/crop_zone_big.png")
print("saved crop_zone_big")

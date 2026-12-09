from PIL import Image
import collections
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w, h = img.size
px = img.load()

# color histogram
cnt = collections.Counter()
for y in range(0, h, 2):
    for x in range(0, w, 2):
        cnt[px[x, y]] += 1
print("top colors:", cnt.most_common(8))

# find cyan-ish pixels (garage outline): high G&B, low R
cyan_pts = [(x, y) for y in range(h) for x in range(w) if px[x, y][1] > 150 and px[x, y][2] > 150 and px[x, y][0] < 120]
if cyan_pts:
    xs = [p[0] for p in cyan_pts]; ys = [p[1] for p in cyan_pts]
    print(f"cyan bbox: x {min(xs)}-{max(xs)}, y {min(ys)}-{max(ys)}, count {len(cyan_pts)}")

# find near-black pixels (stripes / centerline)
black_pts = [(x, y) for y in range(h) for x in range(w) if sum(px[x, y]) < 150]
# cluster black pixels by x to find stripes region
xs = sorted(set(p[0] for p in black_pts))
# print histogram of black x positions in bottom area (y > 60% h)
import numpy as np
bx = np.array([p[0] for p in black_pts if p[1] > h*0.6])
by = np.array([p[1] for p in black_pts if p[1] > h*0.6])
if len(bx):
    print(f"black pts below 60%h: x {bx.min()}-{bx.max()}, y {by.min()}-{by.max()}, n={len(bx)}")
# stripe columns: count black pixels per column in y range of stripes
colcount = collections.Counter(bx.tolist())
stripe_cols = sorted([c for c, n in colcount.items() if n > 20])
print("stripe-ish columns:", stripe_cols[:50])

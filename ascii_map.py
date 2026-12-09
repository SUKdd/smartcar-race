from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w, h = img.size
px = img.load()
# downsample to 96 cols x 105 rows (cell ~5px)
CW, CH = 96, 105
cw, ch = w/CW, h/CH
def classify(p):
    r,g,b = p
    if r>240 and g>240 and b>240: return ' '   # white track -> blank
    if r<70 and g<70 and b<70: return '#'      # black
    if r<110 and g>165 and b>165: return 'C'   # cyan garage
    if abs(r-6)<30 and abs(g-113)<30 and abs(b-209)<30: return '.'  # background blue
    if r>200 and g>220 and b>235: return 'o'   # marker fill
    return '+'                                    # cone/other blue
rows=[]
for j in range(CH):
    line=""
    for i in range(CW):
        x0,x1 = int(i*cw), int((i+1)*cw)
        y0,y1 = int(j*ch), int((j+1)*ch)
        votes={}
        for y in range(y0,y1):
            for x in range(x0,x1):
                c=classify(px[x,y])
                votes[c]=votes.get(c,0)+1
        # priority: black > cyan > marker > cone > white > blue
        for sym in '#Co+ ':
            if votes.get(sym,0) >= (x1-x0)*(y1-y0)*0.30:
                line+=sym; break
        else:
            line+=votes and max(votes,key=votes.get) or ' '
    rows.append(line)
print("legend: ' '=white track, '.'=blue bg, '#'=black line, 'C'=cyan, 'o'=marker, '+'=cone/other")
for j,r in enumerate(rows):
    print(f"{j:3d}|{r}")

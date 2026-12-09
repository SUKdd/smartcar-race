from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w,h=img.size; px=img.load()
def is_cyan(p):
    r,g,b=p
    return g>150 and b>150 and r<130 and (g-r)>60
# ASCII of cyan region x 300-483, y 100-420, cell 3px
x0,x1,y0,y1=300,483,100,420
cell=3
for y in range(y0,y1,cell):
    line=""
    for x in range(x0,x1,cell):
        # sample 3x3 block
        cnt=0
        for dy in range(cell):
            for dx in range(cell):
                if x+dx<w and y+dy<h and is_cyan(px[x+dx,y+dy]): cnt+=1
        line += "#" if cnt>=5 else ("+" if cnt>=2 else ".")
    print(f"{y:4d} {line}")

import fitz, numpy as np, cv2, os
from PIL import Image
W=r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace"
D=os.path.join(W,"_zhineng_map"); DD=os.path.join(W,"智能驾驶赛_赛道矢量图")
def render(p,RW=4000):
    doc=fitz.open(p); pg=doc[0]
    pix=pg.get_pixmap(matrix=fitz.Matrix(RW/pg.rect.width,RW/pg.rect.width))
    im=Image.frombytes("RGB",(pix.width,pix.height),pix.samples); doc.close()
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
R={"圆滑版3":render(os.path.join(D,"赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf")),
   "几何版":render(os.path.join(DD,"赛道矢量图_几何版_1比1_4000x4400mm.pdf"))}
im=Image.open(os.path.join(W,"_smartcar_track","image1.png")).convert("RGB")
im=im.resize((483*8,528*8),Image.LANCZOS)
R["原图lanczos"]=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
im2=Image.open(os.path.join(W,"_smartcar_track","image1.png")).convert("RGB").resize((483*8,528*8),Image.NEAREST)
R["原图nearest"]=cv2.cvtColor(np.array(im2),cv2.COLOR_RGB2BGR)
mmpp={"圆滑版3":1.0,"几何版":1.0,"原图lanczos":4000/(483*8),"原图nearest":4000/(483*8)}
def crop(tag,x0,y0,x1,y1):
    m=mmpp[tag]; im=R[tag]
    return im[int(y0/m):int(y1/m), int(x0/m):int(x1/m)]
for name,(x0,y0,x1,y1) in {"GAREND":(2950,2050,3250,2300),"TLEND":(380,1450,560,1750)}.items():
    tiles=[]
    for tag in ["原图nearest","几何版","圆滑版3"]:
        c=crop(tag,x0,y0,x1,y1)
        Z=int(220/ (c.shape[1])) or 1
        Z=max(1,Z)
        tiles.append((tag,cv2.resize(c,(c.shape[1]*Z,c.shape[0]*Z),interpolation=cv2.INTER_NEAREST)))
    H=max(t.shape[0] for _,t in tiles); Wt=sum(t.shape[1] for _,t in tiles)+16*(len(tiles)+1)
    out=np.full((H+36,Wt,3),255,np.uint8); x=8
    for tag,t in tiles:
        out[36:36+t.shape[0],x:x+t.shape[1]]=t
        cv2.putText(out,tag.replace("原图","ORG_"),(x,26),cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,0,0),2)
        x+=t.shape[1]+16
    cv2.imwrite(os.path.join(D,f"_v4_{name}.png"),out); print(name,out.shape)

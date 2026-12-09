import fitz, os, numpy as np, cv2
from PIL import Image
W="C://Users//SKDD.I5-14600KF-SKDD//Desktop//workbuddy workspace"
D=os.path.join(W,"智能驾驶赛_赛道矢量图"); OUT=os.path.join(W,"_smartcar_track","_cmp")
RW=3000; mpp=4000.0/RW
def render(pdf,target_w=RW):
    doc=fitz.open(pdf); pg=doc[0]
    pix=pg.get_pixmap(matrix=fitz.Matrix(target_w/pg.rect.width,target_w/pg.rect.width))
    im=Image.frombytes("RGB",(pix.width,pix.height),pix.samples); doc.close()
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
vers={"几何版":"赛道矢量图_几何版_1比1_4000x4400mm.pdf","圆滑版2":"赛道矢量图_圆滑版2_1比1_4000x4400mm.pdf","描摹版":"赛道矢量图_1比1_4000x4400mm.pdf","原图":None,"截图1":"T1","截图2":"T2"}
R={}
for k,v in vers.items():
    if k in ("原图","截图1","截图2"): continue
    R[k]=render(os.path.join(D,v))
im=Image.open(os.path.join(W,"_smartcar_track","image1.png")).convert("RGB")
R["原图"]=cv2.cvtColor(np.array(im.resize((RW,int(im.size[1]*RW/im.size[0])),Image.LANCZOS)),cv2.COLOR_RGB2BGR)
CLIP=r"C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/clipboard-images"
R["截图1"]=cv2.imread(os.path.join(CLIP,"clipboard-2026-10-16T10-34-47-592Z-04494b0e.png"))
R["截图2"]=cv2.imread(os.path.join(CLIP,"clipboard-2026-10-16T10-34-47-595Z-86fa1d41.png"))
def tile(img,x0,y0,x1,y1,Z):
    c=img[int(y0/mpp):int(y1/mpp), int(x0/mpp):int(x1/mpp)]
    return cv2.resize(c,(int(c.shape[1]*Z),int(c.shape[0]*Z)),interpolation=cv2.INTER_NEAREST)
jobs=[("CORNER",(300,1350,900,2100),3),("GARAGE",(2450,1450,3250,2200),3)]
for name,(x0,y0,x1,y1),Z in jobs:
    tiles=[]
    for k in ["几何版","圆滑版2","圆滑版","描摹版","原图"]:
        if k in R: tiles.append((k,tile(R[k],x0,y0,x1,y1,Z)))
    H=max(t.shape[0] for _,t in tiles); Wt=sum(t.shape[1] for _,t in tiles)+14*len(tiles)
    c=np.full((H+36,Wt,3),255,np.uint8); x=0
    for k,t in tiles:
        c[36:36+t.shape[0],x:x+t.shape[1]]=t
        cv2.putText(c,k.encode('utf-8').decode('utf-8'),(x+8,26),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,0),2); x+=t.shape[1]+14
    cv2.imwrite(os.path.join(OUT,f"ZOOM_{name}.png"),c); print(name,c.shape)

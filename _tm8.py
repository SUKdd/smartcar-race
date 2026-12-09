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
R={"几何版":render(os.path.join(D,"赛道矢量图_几何版_1比1_4000x4400mm.pdf")),
   "圆滑版2":render(os.path.join(D,"赛道矢量图_圆滑版2_1比1_4000x4400mm.pdf"))}
def tile(img,x0,y0,x1,y1,Z):
    c=img[int(y0/mpp):int(y1/mpp), int(x0/mpp):int(x1/mpp)]
    return cv2.resize(c,(int(c.shape[1]*Z),int(c.shape[0]*Z)),interpolation=cv2.INTER_NEAREST)
jobs=[("CORNER",(300,1300,900,2150),3),("GARAGE",(2400,1400,3300,2250),3)]
for name,(x0,y0,x1,y1),Z in jobs:
    tiles=[("几何版",tile(R["几何版"],x0,y0,x1,y1,Z)),("圆滑版2",tile(R["圆滑版2"],x0,y0,x1,y1,Z))]
    H=max(t.shape[0] for _,t in tiles); Wt=sum(t.shape[1] for _,t in tiles)+20
    c=np.full((H+40,Wt,3),255,np.uint8); x=0
    for k,t in tiles:
        c[40:40+t.shape[0],x:x+t.shape[1]]=t
        cv2.putText(c,k,(x+10,28),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,0),2); x+=t.shape[1]+20
    cv2.imwrite(os.path.join(OUT,f"PAIR_{name}.png"),c); print(name,c.shape)

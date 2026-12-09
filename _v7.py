import fitz, numpy as np, cv2, os
from PIL import Image
W=r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace"; T=os.path.join(W,"智能驾驶赛_赛道矢量图")
def render(p,RW=3000):
    doc=fitz.open(p); pg=doc[0]
    pix=pg.get_pixmap(matrix=fitz.Matrix(RW/pg.rect.width,RW/pg.rect.width))
    im=Image.frombytes("RGB",(pix.width,pix.height),pix.samples); doc.close()
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
ims={"v2":render(os.path.join(T,"赛道矢量图_圆滑版2_1比1_4000x4400mm.pdf")),
     "v3":render(os.path.join(T,"赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf")),
     "jihe":render(os.path.join(T,"赛道矢量图_几何版_1比1_4000x4400mm.pdf"))}
mpp=4000/3000
for name,(x0,y0,x1,y1) in {"TL":(400,1370,530,1700),"GAR":(2990,2040,3210,2300)}.items():
    Z=3; tiles=[]
    for k,im in ims.items():
        c=im[int(y0/mpp):int(y1/mpp), int(x0/mpp):int(x1/mpp)]
        tiles.append((k,cv2.resize(c,(c.shape[1]*Z,c.shape[0]*Z),interpolation=cv2.INTER_NEAREST)))
    H=max(t.shape[0] for _,t in tiles); Wt=sum(t.shape[1] for _,t in tiles)+20*(len(tiles)+1)
    out=np.full((H+40,Wt,3),255,np.uint8); x=20
    for k,t in tiles:
        out[40:40+t.shape[0],x:x+t.shape[1]]=t
        cv2.putText(out,"yuhua-"+k,(x,28),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,0),2)
        x+=t.shape[1]+20
    p=os.path.join(W,"_zhineng_map","_v3",f"cmp_{name}.png")
    cv2.imwrite(p,out); print(p,out.shape)

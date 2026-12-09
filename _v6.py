import fitz, numpy as np, cv2, os
from PIL import Image
W=r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace"; T=os.path.join(W,"智能驾驶赛_赛道矢量图")
def render(p,RW=3000):
    doc=fitz.open(p); pg=doc[0]
    pix=pg.get_pixmap(matrix=fitz.Matrix(RW/pg.rect.width,RW/pg.rect.width))
    im=Image.frombytes("RGB",(pix.width,pix.height),pix.samples); doc.close()
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
A=render(os.path.join(T,"赛道矢量图_圆滑版2_1比1_4000x4400mm.pdf"))
B=render(os.path.join(T,"赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf"))
G=render(os.path.join(T,"赛道矢量图_几何版_1比1_4000x4400mm.pdf"))
mpp=4000/3000
def crop(im,x0,y0,x1,y1):
    return im[int(y0/mpp):int(y1/mpp), int(x0/mpp):int(x1/mpp)]
for name,(x0,y0,x1,y1) in {"TLend":(390,1380,540,1700),"GARend":(2980,2050,3220,2300)}.items():
    a=crop(A,x0,y0,x1,y1); b=crop(B,x0,y0,x1,y1); g=crop(G,x0,y0,x1,y1)
    print(name,"A/B meanabs",np.abs(a.astype(int)-b.astype(int)).mean(), "B/G",np.abs(b.astype(int)-g.astype(int)).mean())
    Z=3
    tiles=[cv2.resize(t,(t.shape[1]*Z,t.shape[0]*Z),interpolation=cv2.INTER_NEAREST) for t in (a,b,g)]
    H=max(t.shape[0] for t in tiles); Wt=sum(t.shape[1] for t in tiles)+40
    out=np.full((H+36,Wt,3),255,np.uint8); x=10
    for lab,t in zip(["v2(round)","v3(butt)","jihe"],tiles):
        out[36:36+t.shape[0],x:x+t.shape[1]]=t
        cv2.putText(out,lab,(x,26),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,0),2); x+=t.shape[1]+20
    cv2.imwrite(os.path.join(W,"_zhineng_map",f"_v6_{name}.png"),out); print("  saved",out.shape)

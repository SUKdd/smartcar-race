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
geo=render(os.path.join(D,"赛道矢量图_几何版_1比1_4000x4400mm.pdf"))
im=Image.open(os.path.join(W,"_smartcar_track","image1.png")).convert("RGB")
org=cv2.cvtColor(np.array(im.resize((483*6,528*6),Image.LANCZOS)),cv2.COLOR_RGB2BGR)  # 6x原图, mpp_org=4000/2898
def tile(img,x0,y0,x1,y1,Z,k_org=False):
    if k_org:
        m=4000.0/(483*6)
        c=img[int(y0/m):int(y1/m), int(x0/m):int(x1/m)]
    else:
        c=img[int(y0/mpp):int(y1/mpp), int(x0/mpp):int(x1/mpp)]
    return cv2.resize(c,(int(c.shape[1]*Z),int(c.shape[0]*Z)),interpolation=cv2.INTER_NEAREST)
for name,(x0,y0,x1,y1) in [("CORNER",(300,1300,900,2150)),("GARAGE",(2400,1400,3300,2250))]:
    a=tile(org,x0,y0,x1,y1,1.0,k_org=True)
    b=tile(geo,x0,y0,x1,y1,3)
    H=max(a.shape[0],b.shape[0]); Wt=a.shape[1]+b.shape[1]+20
    c=np.full((H+40,Wt,3),255,np.uint8)
    c[40:40+a.shape[0],0:a.shape[1]]=a
    c[40:40+b.shape[0],a.shape[1]+20:a.shape[1]+20+b.shape[1]]=b
    cv2.putText(c,"yuan-tu",(10,28),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,0),2)
    cv2.putText(c,"jihe",(a.shape[1]+30,28),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,0),2)
    cv2.imwrite(os.path.join(OUT,f"ORG_{name}.png"),c); print(name,c.shape)

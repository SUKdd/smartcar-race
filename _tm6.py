import fitz, os, numpy as np, cv2
from PIL import Image
W="C://Users//SKDD.I5-14600KF-SKDD//Desktop//workbuddy workspace"
D=os.path.join(W,"智能驾驶赛_赛道矢量图"); OUT=os.path.join(W,"_smartcar_track","_cmp")
CLIP=r"C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/clipboard-images"
RW=2400
def render(pdf,target_w=RW):
    doc=fitz.open(pdf); pg=doc[0]
    pix=pg.get_pixmap(matrix=fitz.Matrix(target_w/pg.rect.width,target_w/pg.rect.width))
    im=Image.frombytes("RGB",(pix.width,pix.height),pix.samples); doc.close()
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
vers={"几何版":"赛道矢量图_几何版_1比1_4000x4400mm.pdf","圆滑版2":"赛道矢量图_圆滑版2_1比1_4000x4400mm.pdf"}
R={k:render(os.path.join(D,v)) for k,v in vers.items()}
# 区域（mm）：T1 左上角, T2 车库
regions={"T1":(213,477,1110,1747),"T2":(2323,1413,3406,2866)}
scale=RW/4000.0*1.0  # px per mm at RW=2400? render width px = RW -> mm/px = 4000/RW
mpp=4000.0/RW
for name,(x0,y0,x1,y1) in regions.items():
    a=R["几何版"][int(y0/mpp):int(y1/mpp), int(x0/mpp):int(x1/mpp)]
    b=R["圆滑版2"][int(y0/mpp):int(y1/mpp), int(x0/mpp):int(x1/mpp)]
    d=np.abs(a.astype(np.int16)-b.astype(np.int16)).max(axis=2)
    m=(d>60).astype(np.uint8)
    ys,xs=np.nonzero(m)
    print(name,"diff bbox px:",xs.min(),ys.min(),xs.max(),ys.max(),"count",len(xs),"shape",a.shape)
    vis=a.copy(); vis[m>0]=(0,0,255)
    Z=max(1,int(1000/max(a.shape[0],a.shape[1])*2))
    big=lambda t: cv2.resize(t,(t.shape[1]*Z,t.shape[0]*Z),interpolation=cv2.INTER_NEAREST)
    row=np.hstack([big(a),np.full((a.shape[0]*Z,16,3),255,np.uint8),big(b),np.full((a.shape[0]*Z,16,3),255,np.uint8),big(vis)])
    cv2.imwrite(os.path.join(OUT,f"CMP_{name}.png"),row)
    print("  saved", row.shape)

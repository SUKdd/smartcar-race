import fitz, numpy as np, cv2, os
from PIL import Image
W=r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace"
D=os.path.join(W,"_zhineng_map"); T=os.path.join(W,"智能驾驶赛_赛道矢量图")
def render(p,RW=2400):
    doc=fitz.open(p); pg=doc[0]
    pix=pg.get_pixmap(matrix=fitz.Matrix(RW/pg.rect.width,RW/pg.rect.width))
    a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)[:,:,:3]
    doc.close(); return cv2.cvtColor(a.copy(),cv2.COLOR_RGB2BGR)
N=render(os.path.join(D,"赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf"))
G=render(os.path.join(T,"赛道矢量图_几何版_1比1_4000x4400mm.pdf"))
mpp=4000/2400
for name_ascii,(x0,y0,x1,y1) in {"T1区":(213,477,1110,1747),"T2区":(2323,1413,3406,2866)}.items():
    a=N[int(y0/mpp):int(y1/mpp), int(x0/mpp):int(x1/mpp)]
    b=G[int(y0/mpp):int(y1/mpp), int(x0/mpp):int(x1/mpp)]
    d=np.abs(a.astype(int)-b.astype(int)).max(axis=2).astype(np.uint8)
    m=(d>60).astype(np.uint8)
    ys,xs=np.nonzero(m)
    print(f"{name_ascii}: 差异像素 {len(xs)}/{d.size} ({100*len(xs)/d.size:.2f}%)  差异范围 x={x0+xs.min()*mpp:.0f}~{x0+xs.max()*mpp:.0f} y={y0+ys.min()*mpp:.0f}~{y0+ys.max()*mpp:.0f}" if len(xs) else f"{name_ascii}: 完全一致")
    vis=b.copy(); vis[m>0]=(0,0,255)
    Z=max(1,int(900/max(vis.shape[:2])))
    Z=1
    t=lambda im_: cv2.resize(im_,(int(im_.shape[1]*Z),int(im_.shape[0]*Z)),interpolation=cv2.INTER_NEAREST)
    out=np.hstack([t(a),np.full((t(a).shape[0],12,3),255,np.uint8),t(vis)])
    cv2.imwrite(os.path.join(D,"_v3",f"RES_{name_ascii}.png"),out); print("   saved",out.shape)

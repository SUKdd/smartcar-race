import fitz, numpy as np, cv2, os
from PIL import Image
W=r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace"
D=os.path.join(W,"_zhineng_map"); T=os.path.join(W,"智能驾驶赛_赛道矢量图")
CLIP=r"C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/clipboard-images"
NEW=os.path.join(D,"赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf")
def render(p,RW=2400):
    doc=fitz.open(p); pg=doc[0]
    pix=pg.get_pixmap(matrix=fitz.Matrix(RW/pg.rect.width,RW/pg.rect.width))
    a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)[:,:,:3]
    doc.close(); return cv2.cvtColor(a.copy(),cv2.COLOR_RGB2BGR)
N=render(NEW)
G=render(os.path.join(T,"赛道矢量图_几何版_1比1_4000x4400mm.pdf"))
tpls={"T1":cv2.imread(os.path.join(CLIP,"clipboard-2026-10-16T10-34-47-592Z-04494b0e.png"),cv2.IMREAD_GRAYSCALE),
      "T2":cv2.imread(os.path.join(CLIP,"clipboard-2026-10-16T10-34-47-595Z-86fa1d41.png"),cv2.IMREAD_GRAYSCALE)}
for name,tpl in tpls.items():
    for tag,im in (("新版",N),("几何版",G)):
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); best=(None,-2)
        for s in [1.45+0.01*i for i in range(16)]:
            w=int(round(tpl.shape[1]*s)); h=int(round(tpl.shape[0]*s))
            tt=cv2.resize(tpl,(w,h),interpolation=cv2.INTER_LINEAR)
            r=cv2.matchTemplate(g,tt,cv2.TM_CCOEFF_NORMED)
            _,mx,_,ml=cv2.minMaxLoc(r)
            if mx>best[1]: best=((mx,s,ml,w,h),mx)
        (mx,s,ml,w,h),_=best
        print(f"截图{name} vs {tag}: NCC={mx:.4f} loc={ml}")
        if tag=="新版":
            x,y=ml; a=im[y:y+h,x:x+w]; b=G[y:y+h,x:x+w]
            Z=1.4
            t=lambda t_: cv2.resize(t_,(int(t_.shape[1]*Z),int(t_.shape[0]*Z)),interpolation=cv2.INTER_NEAREST)
            A,B=t(a),t(b)
            out=np.hstack([A,np.full((A.shape[0],14,3),255,np.uint8),B])
            cv2.putText(out,"v3-patch",(8,26),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,0),2)
            cv2.putText(out,"jihe",(A.shape[1]+30,26),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,0),2)
            cv2.imwrite(os.path.join(D,"_v3",f"FINAL_{name}.png"),out)

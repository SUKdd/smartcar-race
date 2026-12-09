import fitz, numpy as np, cv2, os
from PIL import Image
W=r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace"; T=os.path.join(W,"智能驾驶赛_赛道矢量图")
PPM=8
def crop_mm(p,x0,y0,x1,y1,ppm=PPM):
    doc=fitz.open(p); pg=doc[0]
    z=ppm*25.4/72.0
    r=fitz.Rect(x0*72/25.4,y0*72/25.4,x1*72/25.4,y1*72/25.4)
    pix=pg.get_pixmap(matrix=fitz.Matrix(z,z), clip=r)
    a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)[:,:,:3]
    doc.close(); return cv2.cvtColor(a.copy(),cv2.COLOR_RGB2GRAY)
X0,Y0,X1,Y1=300,900,800,1600
G={k:crop_mm(os.path.join(T,f),X0,Y0,X1,Y1) for k,f in [("v3","赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf"),("jihe","赛道矢量图_几何版_1比1_4000x4400mm.pdf")]}
def run(g,y):
    row=g[int((y-Y0)*PPM)]
    idx=np.nonzero(row<100)[0]
    if len(idx)==0: return None
    # 取最靠右的连续段
    segs=[]; s=idx[0]; prev=idx[0]
    for i in idx[1:]:
        if i>prev+1: segs.append((s,prev)); s=i
        prev=i
    segs.append((s,prev))
    a,b=segs[-1]
    return (X0+a/PPM, X0+(b+1)/PPM)
print("  y    v3_c   jihe_c   Δc    v3_w  jihe_w  Δw")
best=None
for y in range(920,1580,10):
    a=run(G["v3"],y); b=run(G["jihe"],y)
    if not a or not b: continue
    ca,cb=(a[0]+a[1])/2,(b[0]+b[1])/2; wa,wb=a[1]-a[0],b[1]-b[0]
    d=abs(cb-ca)
    if best is None or d<best[0]: best=(d,y,ca,cb,wa,wb)
    if y%40==0 or d<0.5:
        print(f"{y:5d} {ca:7.1f} {cb:7.1f} {cb-ca:6.1f}  {wa:5.1f} {wb:5.1f} {wb-wa:5.1f}")
print("最佳接缝:",best)

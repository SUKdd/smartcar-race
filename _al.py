import fitz, numpy as np, cv2, os
from PIL import Image
T=r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/智能驾驶赛_赛道矢量图"
def crop_gray(p,x0,y0,x1,y1,ppm=8):
    doc=fitz.open(p); pg=doc[0]
    z=ppm*25.4/72.0   # px per pt  (mm -> in -> pt)  ppm px per mm
    pix=pg.get_pixmap(matrix=fitz.Matrix(z,z), clip=fitz.Rect(x0*72/25.4,y0*72/25.4,x1*72/25.4,y1*72/25.4))
    a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)
    doc.close()
    return cv2.cvtColor(a[:,:,:3],cv2.COLOR_RGB2GRAY), z
def runs(gray_row, thr=100):
    idx=np.nonzero(gray_row<thr)[0]
    if len(idx)==0: return []
    out=[]; s=idx[0]; prev=idx[0]
    for i in idx[1:]:
        if i>prev+1: out.append((s,prev)); s=i
        prev=i
    out.append((s,prev)); return out
V={}
for k,f in [("v3","赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf"),("jihe","赛道矢量图_几何版_1比1_4000x4400mm.pdf")]:
    g,z=crop_gray(os.path.join(T,f),400,1200,540,1600)
    V[k]=(g,z)
z=V["v3"][1]; print("ppm",z)
print("=== ① 左侧竖线：逐行 x 中心 / 宽度  (mm) ===")
for y in range(1210,1600,20):
    row=int((y-1200)*z)
    line=f"y={y:5d}"
    for k in ("v3","jihe"):
        g=V[k][0]; rs=runs(g[row])
        if rs:
            s,e=rs[0]; line+=f"  {k}: c={(400+(s+e)/2/z):7.2f} w={(e-s+1)/z:5.2f}"
        else: line+=f"  {k}: -"
    print(line)

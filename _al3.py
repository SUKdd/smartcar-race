import fitz, numpy as np, cv2, os
from PIL import Image
W=r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace"; T=os.path.join(W,"智能驾驶赛_赛道矢量图")
PPM=8; MM2PX=PPM
def crop_mm(p,x0,y0,x1,y1,ppm=PPM):
    doc=fitz.open(p); pg=doc[0]
    z=ppm*25.4/72.0
    r=fitz.Rect(x0*72/25.4,y0*72/25.4,x1*72/25.4,y1*72/25.4)
    pix=pg.get_pixmap(matrix=fitz.Matrix(z,z), clip=r)
    a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)[:,:,:3]
    doc.close(); return cv2.cvtColor(a.copy(),cv2.COLOR_RGB2GRAY)
X0,Y0,X1,Y1=380,600,560,1580
G={}
for k,f in [("v3","赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf"),("jihe","赛道矢量图_几何版_1比1_4000x4400mm.pdf")]:
    G[k]=crop_mm(os.path.join(T,f),X0,Y0,X1,Y1)
# 原图
im=Image.open(os.path.join(W,"_smartcar_track","image1.png")).convert("L")
SX,SY=4000/483,4400/528
Z=8
big=np.array(im.resize((483*Z,528*Z),Image.NEAREST))
def orig_center(y):
    yy=int(y/SY*Z); row=big[yy]
    x0=int(X0/SX*Z); x1=int(X1/SX*Z)
    seg=row[x0:x1]; idx=np.nonzero(seg<100)[0]
    if len(idx)==0: return None,None
    return X0+(idx[0]+idx[-1])/2/Z*SX, (idx[-1]-idx[0]+1)/Z*SX
def center(g,y,x0=X0):
    row=g[int((y-Y0)*MM2PX)]; idx=np.nonzero(row<100)[0]
    if len(idx)==0: return None,None
    return x0+(idx[0]+idx[-1])/2/MM2PX, (idx[-1]-idx[0]+1)/MM2PX
print("   y      v3_c    jihe_c   Δ(jihe-v3)   v3_w  jihe_w   原图_c 原图_w")
for y in range(620,1580,40):
    cv,cw=center(G["v3"],y); jv,jw=center(G["jihe"],y); ov,ow=orig_center(y)
    f=lambda v:("%7.1f"%v) if v is not None else "   -   "
    print(f"{y:6d}  {f(cv)} {f(jv)}  {('%7.1f'%(jv-cv)) if (cv and jv) else '   -   '}  {f(cw)} {f(jw)}   {f(ov)} {f(ow)}")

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
X0,Y0,X1,Y1=2950,1950,3260,2260
G={}
for k,f in [("v3","赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf"),("jihe","赛道矢量图_几何版_1比1_4000x4400mm.pdf")]:
    G[k]=crop_mm(os.path.join(T,f),X0,Y0,X1,Y1)
im=Image.open(os.path.join(W,"_smartcar_track","image1.png")).convert("L")
SX,SY=4000/483,4400/528
Z=8; big=np.array(im.resize((483*Z,528*Z),Image.NEAREST))
def runs(row,x0,ppm=PPM):
    idx=np.nonzero(row<100)[0]
    if len(idx)==0: return []
    out=[]; s=idx[0]; prev=idx[0]
    for i in idx[1:]:
        if i>prev+1: out.append((s,prev)); s=i
        prev=i
    out.append((s,prev))
    return [(x0+a/ppm,x0+(b+1)/ppm) for a,b in out]
def show(y):
    rowv=G["v3"][int((y-Y0)*PPM)]; rowj=G["jihe"][int((y-Y0)*PPM)]
    rowo=big[int(y/SY*Z)][int(X0/SX*Z):int(X1/SX*Z)]
    rv=[(round(a,1),round(b,1)) for a,b in runs(rowv,X0)]
    rj=[(round(a,1),round(b,1)) for a,b in runs(rowj,X0)]
    iv=np.nonzero(rowo<100)[0]
    ro=[(round(X0+iv[0]/Z*SX,1),round(X0+(iv[-1]+1)/Z*SX,1))] if len(iv) else []
    print(f"y={y:5d}  v3={rv}  jihe={rj}  orig={ro}")
for y in range(1960,2240,20): show(y)

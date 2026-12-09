import fitz, numpy as np, cv2, os
W=r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace"; D=os.path.join(W,"_zhineng_map")
def crop(p,x0,y0,x1,y1,ppm=8):
    doc=fitz.open(p); pg=doc[0]
    z=ppm*25.4/72.0
    r=fitz.Rect(x0*72/25.4,y0*72/25.4,x1*72/25.4,y1*72/25.4)
    pix=pg.get_pixmap(matrix=fitz.Matrix(z,z), clip=r)
    a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)[:,:,:3]
    doc.close(); return a.copy()
p=os.path.join(D,"赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf")
A=crop(p,330,940,640,1640,8)   # 覆盖窗口①
# 统计：窗口边界处的列/行均值，看有无台阶
g=A[:,:,0].astype(float)
colmean=g.mean(0)
rowmean=g.mean(1)
import numpy as np
print("列均值 前 40 列:", np.round(colmean[:40],2))
print("列均值 90~100:", np.round(colmean[90:100],2))
print("列均值 180~195:", np.round(colmean[180:195],2))
print("行均值 55~70 (y=1000 附近):", np.round(rowmean[55:70],2))
PFX=os.path.join(D,"_v3")
cv2.imwrite(os.path.join(PFX,"patchzone_TL.png"), cv2.cvtColor(A,cv2.COLOR_RGB2BGR))
print("saved")

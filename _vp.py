import fitz, numpy as np, cv2, os
W=r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace"
D=os.path.join(W,"_zhineng_map"); T=os.path.join(W,"智能驾驶赛_赛道矢量图")
PPM=8
def crop(p,x0,y0,x1,y1,ppm=PPM):
    doc=fitz.open(p); pg=doc[0]
    z=ppm*25.4/72.0
    r=fitz.Rect(x0*72/25.4,y0*72/25.4,x1*72/25.4,y1*72/25.4)
    pix=pg.get_pixmap(matrix=fitz.Matrix(z,z), clip=r)
    a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)[:,:,:3]
    doc.close(); return a.copy()
NEW=os.path.join(D,"赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf")
GEO=os.path.join(T,"赛道矢量图_几何版_1比1_4000x4400mm.pdf")
OLD=os.path.join(T,"赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf")   # 交付目录里未打补丁的旧版
V2=os.path.join(T,"赛道矢量图_圆滑版2_1比1_4000x4400mm.pdf")
for name,(x0,y0,x1,y1) in {"窗①":(400,1000,540,1560),"窗②":(3040,2165,3200,2240)}.items():
    a=crop(NEW,x0,y0,x1,y1); b=crop(GEO,x0,y0,x1,y1)
    d=np.abs(a.astype(int)-b.astype(int)).max(axis=2)
    print(f"{name}  新版 vs 几何版：>60 的像素 {int((d>60).sum())}/{d.size}  最大差 {d.max()}")
# 接缝检查：窗口上方 120mm 内，新版与几何版的横向差
for name,(x0,y0,x1,y1) in {"①接缝上方":(400,880,540,1000),"②接缝上方":(3040,2045,3200,2165)}.items():
    a=crop(NEW,x0,y0,x1,y1); b=crop(GEO,x0,y0,x1,y1)
    d=np.abs(a.astype(int)-b.astype(int)).max(axis=2)
    print(f"{name}（窗外，应为旧几何） 新版 vs 几何版 >60 像素 {int((d>60).sum())}/{d.size}")
# 全图：新补丁版 vs 旧圆滑版3
def render(p,RW=2000):
    doc=fitz.open(p); pg=doc[0]
    pix=pg.get_pixmap(matrix=fitz.Matrix(RW/pg.rect.width,RW/pg.rect.width))
    a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)[:,:,:3]
    doc.close(); return a.copy()
A=render(OLD); B=render(NEW); dd=np.abs(A.astype(int)-B.astype(int)).max(axis=2)
ys,xs=np.nonzero(dd>60)
print("旧v3 → 补丁v3 全图差异像素 %d (%.4f%%)"%(len(xs),100*len(xs)/dd.size))
if len(xs):
    from collections import Counter
    mpp=4000/2000; c=Counter(zip((xs//80).tolist(),(ys//80).tolist()))
    for (gx,gy),n in c.most_common(6): print("   x=%d~%d y=%d~%d : %dpx"%(gx*80*mpp,(gx+1)*80*mpp,gy*80*mpp,(gy+1)*80*mpp,n))
# 尺寸
doc=fitz.open(NEW); pg=doc[0]; print("新版页面 %.1f x %.1f mm, %d 页"%(pg.rect.width/72*25.4,pg.rect.height/72*25.4,len(doc)))

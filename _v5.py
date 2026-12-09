import fitz, numpy as np, cv2, os
from PIL import Image
W=r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace"
T=os.path.join(W,"智能驾驶赛_赛道矢量图")
def render(p,RW=2000):
    doc=fitz.open(p); pg=doc[0]
    pix=pg.get_pixmap(matrix=fitz.Matrix(RW/pg.rect.width,RW/pg.rect.width))
    im=Image.frombytes("RGB",(pix.width,pix.height),pix.samples); doc.close()
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
A=render(os.path.join(T,"赛道矢量图_圆滑版2_1比1_4000x4400mm.pdf"))
B=render(os.path.join(T,"赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf"))
d=np.abs(A.astype(np.int16)-B.astype(np.int16)).max(axis=2).astype(np.uint8)
ys,xs=np.nonzero(d>60)
print("全图差异像素:",len(xs),"占 %.4f%%"%(100*len(xs)/d.size))
mpp=4000/2000
if len(xs):
    # 差异聚类：按 100px 网格聚合
    from collections import Counter
    c=Counter(zip((xs//120).tolist(),(ys//120).tolist()))
    for (gx,gy),n in c.most_common(8):
        print(f"  区域 x={gx*120*mpp:.0f}~{(gx+1)*120*mpp:.0f}mm y={gy*120*mpp:.0f}~{(gy+1)*120*mpp:.0f}mm  {n}px")
cv2.imwrite(os.path.join(W,"_zhineng_map","_v5_diff.png"), d)

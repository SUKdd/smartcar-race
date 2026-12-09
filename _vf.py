import fitz, numpy as np, cv2, os, re
W=r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace"; T=os.path.join(W,"智能驾驶赛_赛道矢量图")
NEW=os.path.join(T,"赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf")
# 交付校验
doc=fitz.open(NEW); pg=doc[0]
print("1:1 PDF: %d 页  %.1f x %.1f mm"%(len(doc),pg.rect.width/72*25.4,pg.rect.height/72*25.4))
import zlib
s=open(NEW,'rb').read()
print("  含位图:", b'/Image' in s, " 含字体:", s.count(b'/FontFile'))
sv=open(os.path.join(T,"赛道矢量图_圆滑版3_1比1_4000x4400mm.svg"),encoding="utf-8").read()
print("  SVG: geo_patch=%s  clipPath=%s  size=%d" % ('id="geo_patch"' in sv, 'geoPatchIn' in sv, len(sv)))
from PIL import Image
print("  预览:", Image.open(os.path.join(T,"赛道矢量图_圆滑版3_高清预览_2000px.png")).size)
# 三版对比图（ASCII 文件名）
def render(p,RW=3000):
    d=fitz.open(p); pg=d[0]
    pix=pg.get_pixmap(matrix=fitz.Matrix(RW/pg.rect.width,RW/pg.rect.width))
    a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)[:,:,:3]
    d.close(); return cv2.cvtColor(a.copy(),cv2.COLOR_RGB2BGR)
V={"v2old":render(os.path.join(T,"赛道矢量图_圆滑版2_1比1_4000x4400mm.pdf")),
   "v3new":render(NEW),
   "jihe":render(os.path.join(T,"赛道矢量图_几何版_1比1_4000x4400mm.pdf"))}
mpp=4000/3000
for name,(x0,y0,x1,y1) in {"TL":(400,1370,530,1700),"GAR":(2990,2040,3210,2300)}.items():
    Z=3; tiles=[]
    for k,im in V.items():
        c=im[int(y0/mpp):int(y1/mpp), int(x0/mpp):int(x1/mpp)]
        tiles.append((k,cv2.resize(c,(c.shape[1]*Z,c.shape[0]*Z),interpolation=cv2.INTER_NEAREST)))
    H=max(t.shape[0] for _,t in tiles); Wt=sum(t.shape[1] for _,t in tiles)+20*(len(tiles)+1)
    out=np.full((H+40,Wt,3),255,np.uint8); x=20
    for k,t in tiles:
        out[40:40+t.shape[0],x:x+t.shape[1]]=t
        cv2.putText(out,k,(x,28),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,0),2); x+=t.shape[1]+20
    cv2.imwrite(os.path.join(W,"_zhineng_map","_v3",f"final_{name}.png"),out); print("  ",name,out.shape)

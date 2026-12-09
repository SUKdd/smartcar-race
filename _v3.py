import fitz, numpy as np, cv2, os
from PIL import Image
D=r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_zhineng_map"
CLIP=r"C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/clipboard-images"
for f,exp in [("赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf",(4000.16,4399.87)),("赛道矢量图_圆滑版3_标注版_A1_1比10.pdf",(594.0,841.0))]:
    doc=fitz.open(os.path.join(D,f)); pg=doc[0]
    w=pg.rect.width/72*25.4; h=pg.rect.height/72*25.4
    print(f"{f}: {len(doc)}页  {w:.1f} x {h:.1f} mm   (期望 {exp})")
    doc.close()
print("preview:",Image.open(os.path.join(D,"赛道矢量图_圆滑版3_高清预览_2000px.png")).size)
# 渲染 1:1 与 几何版 对比
RW=2400; mpp=4000.0/RW
def render(p):
    doc=fitz.open(p); pg=doc[0]
    pix=pg.get_pixmap(matrix=fitz.Matrix(RW/pg.rect.width,RW/pg.rect.width))
    im=Image.frombytes("RGB",(pix.width,pix.height),pix.samples); doc.close()
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
V={}
V["圆滑版3"]=render(os.path.join(D,"赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf"))
DD=r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/智能驾驶赛_赛道矢量图"
V["几何版"]=render(os.path.join(DD,"赛道矢量图_几何版_1比1_4000x4400mm.pdf"))
tpls={"T1":cv2.imread(os.path.join(CLIP,"clipboard-2026-10-16T10-34-47-592Z-04494b0e.png"),cv2.IMREAD_GRAYSCALE),
      "T2":cv2.imread(os.path.join(CLIP,"clipboard-2026-10-16T10-34-47-595Z-86fa1d41.png"),cv2.IMREAD_GRAYSCALE)}
OUT=os.path.join(D,"_v3")
os.makedirs(OUT,exist_ok=True)
for name,tpl in tpls.items():
    for tag,im in V.items():
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); best=(None,-2)
        for s in [1.45+0.01*i for i in range(16)]:
            w=int(round(tpl.shape[1]*s)); h=int(round(tpl.shape[0]*s))
            tt=cv2.resize(tpl,(w,h),interpolation=cv2.INTER_LINEAR)
            r=cv2.matchTemplate(g,tt,cv2.TM_CCOEFF_NORMED)
            _,mx,_,ml=cv2.minMaxLoc(r)
            if mx>best[1]: best=((mx,s,ml,w,h),mx)
        (mx,s,ml,w,h),_=best
        print(f"  截图{name} vs {tag}: NCC={mx:.4f} scale={s:.2f} loc={ml}")
        if tag=="圆滑版3":
            x,y=ml
            crop=im[y:y+h,x:x+w]; ref=V["几何版"][y:y+h,x:x+w]
            tile=lambda t: cv2.resize(t,(int(t.shape[1]*1.4),int(t.shape[0]*1.4)),interpolation=cv2.INTER_NEAREST)
            a,b=tile(crop),tile(ref)
            row=np.hstack([a,np.full((a.shape[0],14,3),255,np.uint8),b])
            cv2.putText(row,"new",(8,26),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,0),2)
            cv2.putText(row,"jihe",(a.shape[1]+30,26),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,0),2)
            cv2.imwrite(os.path.join(OUT,f"CHK_{name}.png"),row)

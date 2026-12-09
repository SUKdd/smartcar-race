import fitz, os, numpy as np, cv2
from PIL import Image
W="C://Users//SKDD.I5-14600KF-SKDD//Desktop//workbuddy workspace"
D=os.path.join(W,"智能驾驶赛_赛道矢量图"); OUT=os.path.join(W,"_smartcar_track","_cmp")
CLIP=r"C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/clipboard-images"
tpls={"T1":cv2.imread(os.path.join(CLIP,"clipboard-2026-10-16T10-34-47-592Z-04494b0e.png"),cv2.IMREAD_GRAYSCALE),
      "T2":cv2.imread(os.path.join(CLIP,"clipboard-2026-10-16T10-34-47-595Z-86fa1d41.png"),cv2.IMREAD_GRAYSCALE)}
RW=2400
def render(pdf,target_w=RW):
    doc=fitz.open(pdf); pg=doc[0]
    pix=pg.get_pixmap(matrix=fitz.Matrix(target_w/pg.rect.width,target_w/pg.rect.width))
    im=Image.frombytes("RGB",(pix.width,pix.height),pix.samples); doc.close()
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
vers={"几何版":"赛道矢量图_几何版_1比1_4000x4400mm.pdf","圆滑版2":"赛道矢量图_圆滑版2_1比1_4000x4400mm.pdf","圆滑版":"赛道矢量图_圆滑版_1比1_4000x4400mm.pdf","等宽版":"赛道矢量图_等宽版_1比1_4000x4400mm.pdf","描摹版":"赛道矢量图_1比1_4000x4400mm.pdf"}
rends={k:render(os.path.join(D,v)) for k,v in vers.items()}
for name,tpl in tpls.items():
    print("=====",name, flush=True)
    res={}
    for tag,src in rends.items():
        g=cv2.cvtColor(src,cv2.COLOR_BGR2GRAY)
        best=(None,-2)
        for s in [1.40+0.01*i for i in range(26)]:
            w=int(round(tpl.shape[1]*s)); h=int(round(tpl.shape[0]*s))
            if w>=g.shape[1] or h>=g.shape[0]: continue
            tt=cv2.resize(tpl,(w,h),interpolation=cv2.INTER_LINEAR)
            r=cv2.matchTemplate(g,tt,cv2.TM_CCOEFF_NORMED)
            _,mx,_,ml=cv2.minMaxLoc(r)
            if mx>best[1]: best=((mx,s,ml,w,h),mx)
        (mx,s,ml,w,h),_=best
        print(f"  {tag:6s} NCC={mx:.4f} scale={s:.2f} loc={ml} {w}x{h}", flush=True)
        res[tag]=(s,ml,w,h)
    s,ml,w,h=res["几何版"]
    Z=1.0
    tiles=[("LUEJIE",cv2.cvtColor(cv2.resize(tpl,(w,h),interpolation=cv2.INTER_AREA),cv2.COLOR_GRAY2BGR))]
    for tag in ["几何版","圆滑版2","圆滑版","描摹版"]:
        x,y=ml
        tiles.append((tag,rends[tag][y:y+h,x:x+w]))
    tiles=[(k,cv2.resize(t,(int(t.shape[1]*Z),int(t.shape[0]*Z)),interpolation=cv2.INTER_NEAREST)) for k,t in tiles]
    H=max(t.shape[0] for _,t in tiles); Wt=sum(t.shape[1] for _,t in tiles)+12*len(tiles)
    c=np.full((H+34,Wt,3),255,np.uint8); x=0
    for k,t in tiles:
        c[34:34+t.shape[0],x:x+t.shape[1]]=t[:,:,:3]
        cv2.putText(c,k,(x+8,24),cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,0,0),2); x+=t.shape[1]+12
    cv2.imwrite(os.path.join(OUT,f"BIG_{name}.png"),c)
    x,y=ml
    a=rends["几何版"][y:y+h,x:x+w].astype(np.int16); b=rends["圆滑版2"][y:y+h,x:x+w].astype(np.int16)
    d=np.abs(a-b).max(axis=2).astype(np.uint8)
    mask=(d>60).astype(np.uint8)*255
    print("   diffpx(>60)=",int((mask>0).sum()),"/",w*h, flush=True)
    vis=rends["几何版"][y:y+h,x:x+w].copy()
    vis[mask>0]=(0,0,255)
    cv2.imwrite(os.path.join(OUT,f"DIFF_{name}.png"),vis)

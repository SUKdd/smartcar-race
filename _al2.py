import fitz, numpy as np, cv2, os
T=r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/智能驾驶赛_赛道矢量图"
def crop(p,x0,y0,x1,y1,ppm=8):
    doc=fitz.open(p); pg=doc[0]
    z=ppm*25.4/72.0
    r=fitz.Rect(x0*72/25.4,y0*72/25.4,x1*72/25.4,y1*72/25.4)
    pix=pg.get_pixmap(matrix=fitz.Matrix(z,z), clip=r)
    a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)
    doc.close()
    return a[:,:,:3].copy(), z
for k,f in [("v3","赛道矢量图_圆滑版3_1比1_4000x4400mm.pdf"),("jihe","赛道矢量图_几何版_1比1_4000x4400mm.pdf")]:
    a,z=crop(os.path.join(T,f),400,1200,540,1600)
    print(k,a.shape,"z=%.4f"%z,"-> 每mm像素=%.3f"%(z*72/25.4))
    cv2.imwrite("_al_%s.png"%k, cv2.cvtColor(a,cv2.COLOR_RGB2BGR))

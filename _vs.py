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
A=crop(p,300,900,700,1700)
# 窗口 x 400~540, y 1000~1560 -> 在裁剪图内的像素范围
def px(x,y): return A[int((y-900)*8), int((x-300)*8)]
for (x,y,tag) in [(350,1300,"窗左外"),(420,1300,"窗内左"),(530,1300,"窗内右"),(600,1300,"窗右外"),
                  (350,950,"窗上左外"),(470,1050,"窗内上"),(470,1500,"窗内下"),(470,1650,"窗下外"),
                  (450,700,"更上")]:
    print(tag,(x,y),px(x,y))

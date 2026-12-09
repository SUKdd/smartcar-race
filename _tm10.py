import numpy as np, cv2, os
from PIL import Image
W="C://Users//SKDD.I5-14600KF-SKDD//Desktop//workbuddy workspace"
im=Image.open(os.path.join(W,"_smartcar_track","image1.png")).convert("RGB")
Z=12
big=cv2.cvtColor(np.array(im.resize((im.size[0]*Z,im.size[1]*Z),Image.NEAREST)),cv2.COLOR_RGB2BGR)
mpp=4000.0/(483*Z)   # mm per px
def crop(x0,y0,x1,y1):
    return big[int(y0/mpp):int(y1/mpp), int(x0/mpp):int(x1/mpp)]
a=crop(2900,1950,3350,2350)
cv2.imwrite(os.path.join(W,"_smartcar_track","_cmp","ORIG_gar_end.png"),a)
print(a.shape, mpp)
# 也画一遍 1x 原图像素网格坐标

"""提取横路区域(y 40..148)内的浅灰虚线轨迹。"""
from PIL import Image

IM = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
px = IM.load()
OFF = 3
BG = (6, 113, 209)
DB = (4, 55, 173)
CY = (6, 192, 209)


def at(x, y):
    return px[x-OFF, y-OFF]


def cls(c):
    if abs(c[0]-BG[0]) < 45 and abs(c[1]-BG[1]) < 45 and abs(c[2]-BG[2]) < 45:
        return 'B'
    if abs(c[0]-CY[0]) < 45 and abs(c[1]-CY[1]) < 45 and abs(c[2]-CY[2]) < 45:
        return 'C'
    if c[0] < 105 and c[1] < 105 and c[2] < 105:
        return 'K'
    if c[0] > 252 and c[1] > 252 and c[2] > 252:
        return '.'
    if abs(c[0]-DB[0]) < 45 and abs(c[1]-DB[1]) < 45 and abs(c[2]-DB[2]) < 45:
        return 'D'
    return '?'


print("=== y=40..150 逐行分类 (? = 虚线/标记圆) ===")
for y in range(40, 152, 3):
    row = ''.join(cls(at(x, y)) for x in range(95, 400, 4))
    print(f"{y:3d} {row}")
print("     " + ''.join('|' if (x-95) % 60 == 0 else ' ' for x in range(95, 400, 4)))
print("     " + ''.join(str((x//100) % 10) for x in range(95, 400, 4)))

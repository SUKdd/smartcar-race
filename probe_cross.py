"""核实 y=350..470 各行的道路(白)/内场(蓝)分布，确认底部双U弯拓扑。"""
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
    if abs(c[0]-BG[0]) < 40 and abs(c[1]-BG[1]) < 40 and abs(c[2]-BG[2]) < 40:
        return 'B'   # 背景蓝
    if abs(c[0]-CY[0]) < 40 and abs(c[1]-CY[1]) < 40 and abs(c[2]-CY[2]) < 40:
        return 'C'   # 挡板青
    if c[0] < 105 and c[1] < 105 and c[2] < 105:
        return 'K'   # 黑
    if c[0] > 235 and c[1] > 235 and c[2] > 235:
        return '.'   # 白(道路)
    return '?'


for y in list(range(330, 400, 10)) + list(range(400, 490, 8)):
    row = ''.join(cls(at(x, y)) for x in range(20, 470, 6))
    print(f"y={y:3d} {row}")
print("      " + ''.join('|' if (x-20) % 60 == 0 else ' ' for x in range(20, 470, 6)))
print("      " + ''.join(str((x//100) % 10) for x in range(20, 470, 6)))

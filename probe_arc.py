"""细扫左/右横路-竖线过渡弧，确认中心线连续路径。"""
from PIL import Image

IM = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
px = IM.load()
OFF = 3


def at(x, y):
    return px[x-OFF, y-OFF]


def is_black(c):
    return c[0] < 105 and c[1] < 105 and c[2] < 105


print("=== 左过渡区 y=92..145, x=48..125 ===")
for y in range(92, 146, 2):
    row = ''.join('#' if is_black(at(x, y)) else '.' for x in range(48, 126))
    print(f"{y:3d} {row}")
print("     " + ''.join(str(x % 10) for x in range(48, 126)))

print()
print("=== 右过渡区 y=88..170, x=355..435 ===")
for y in range(88, 172, 3):
    row = ''.join('#' if is_black(at(x, y)) else '.' for x in range(355, 436))
    print(f"{y:3d} {row}")
print("     " + ''.join(str(x % 10) for x in range(355, 436)))

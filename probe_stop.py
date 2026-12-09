"""细扫 S 弯顶端连接区 + 底部 U 弯底，确定 comp0 内部连通路径。"""
from PIL import Image

IM = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
px = IM.load()
OFF = 3


def at(x, y):
    return px[x-OFF, y-OFF]


def is_black(c):
    return c[0] < 105 and c[1] < 105 and c[2] < 105


print("=== S弯顶端区 y=334..360, x=215..275 ===")
for y in range(334, 361):
    row = ''.join('#' if is_black(at(x, y)) else '.' for x in range(215, 276))
    print(f"y={y:3d} {row}")
print("     " + ''.join(str(x % 10) for x in range(215, 276)))

print()
print("=== 底部 U 弯底 y=462..486, x=75..135 与 x=345..405 ===")
for y in range(462, 487):
    l = ''.join('#' if is_black(at(x, y)) else '.' for x in range(75, 136))
    r = ''.join('#' if is_black(at(x, y)) else '.' for x in range(345, 406))
    print(f"y={y:3d} {l}   {r}")
print("     " + ''.join(str(x % 10) for x in range(75, 136)) + "   " + ''.join(str(x % 10) for x in range(345, 406)))

print()
print("=== 左竖线 comp0 上端 y=300..315, x=48..62 ===")
for y in range(300, 316):
    row = ''.join('#' if is_black(at(x, y)) else '.' for x in range(48, 63))
    print(f"y={y:3d} {row}")
print("     " + ''.join(str(x % 10) for x in range(48, 63)))

print()
print("=== 右竖线 comp0 上端 y=300..315, x=420..434 ===")
for y in range(300, 316):
    row = ''.join('#' if is_black(at(x, y)) else '.' for x in range(420, 435))
    print(f"y={y:3d} {row}")
print("     " + ''.join(str(x % 10) for x in range(420, 435)))

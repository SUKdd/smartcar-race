# SKILL：多份 PDF 合并成一本带目录的书

> 给任何能跑 Python 的 AI 用。照着做，别自己发明轮子。
> 已验证环境：Windows + PyMuPDF 1.27.1 + Python 3.13

---

## 0 先确认环境（30 秒）

```python
import fitz
print(fitz.__doc__)   # 要能看到版本号
```

没有就装：
```
pip install pymupdf --index-url https://pypi.org/simple
```

**Windows 上 Python 路径可能是**（本机实测可用）：
`C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/binaries/python/versions/3.13.12/python.exe`

---

## 1 核心难点只有三个

很多人第一次做会在这三处翻车，先看这几条能省两小时。

### 1.1 中文字体：不传 fontfile 就是一堆方块

```python
# 错：中文全变 □□□
page.insert_text((72, 100), "期末复习全书", fontsize=28)

# 对：必须指定字体文件
page.insert_text(
    (72, 100), "期末复习全书",
    fontsize=28,
    fontname="china-s",              # 自定义名，随便取但要一致
    fontfile="C:/Windows/Fonts/simhei.ttf",   # 黑体，标题用
)
```

**宋体是 .ttc（字体集合），要多一步**：

```python
page.insert_text(
    (72, 120), "正文内容",
    fontsize=11,
    fontname="china-ss",
    fontfile="C:/Windows/Fonts/simsun.ttc",
)
```

`.ttc` 用 `fontfile` 指向文件本身即可，PyMuPDF 会取第一个字面。如果报错，改用 `C:/Windows/Fonts/simsun.ttf`（部分系统有）。

**可用字体路径速查**：
| 字体 | 路径 |
|---|---|
| 黑体 | `C:/Windows/Fonts/simhei.ttf` |
| 宋体 | `C:/Windows/Fonts/simsun.ttc` |
| 微软雅黑 | `C:/Windows/Fonts/msyh.ttc` |
| 楷体 | `C:/Windows/Fonts/simkai.ttf` |

### 1.2 目录页码：要算「印刷页码」，不是绝对页序

**这是最容易错的地方。**

一本书的结构：

```
物理页 1        → 封面
物理页 2 ~ N    → 目录（N 取决于章节多少）
物理页 N+1      → 正文第 1 页   ← 目录里要写"1"
物理页 N+2      → 正文第 2 页   ← 目录里要写"2"
```

所以：

```python
# 先合并正文，记录每章的物理起始页
body_start_pdf_page = cover_pages + toc_pages + 1   # 正文第一页的物理页号
# 印刷页码 = 物理页号 - body_start_pdf_page + 1
printed_page = chapter_pdf_page - body_start_pdf_page + 1
```

**正确做法是两遍**：

1. **第一遍**：只合并正文，记下每章插入时的 `doc.page_count`（即该章起始物理页）
2. **第二遍**：算出目录需要几页 → 重新生成整本书（封面 + 目录 + 正文），此时每章物理页 = 原来的 + 目录页数
3. **第三遍（可选）**：验证目录里写的页码翻过去是不是对的

**投机办法**：如果目录固定占 2 页，那就 `body_start = 1 + 2 + 1 = 4`，直接算。**章节少于一页目录就别搞两遍。**

### 1.3 书签：层级用列表嵌套

```python
toc = [
    [1, "第一章 概率论", 4],          # [层级, 标题, 物理页号]
    [2, "速成讲义", 4],
    [2, "模拟卷", 24],
    [1, "第二章 复变函数", 34],
    [2, "期中模拟卷", 34],
]
doc.set_toc(toc)
```

- 层级从 1 开始，**数字越小越靠外**
- 页码用 **1-based 物理页号**（不是 0-based）
- `set_toc` 要在保存前调用

---

## 2 完整骨架（可直接改）

```python
import fitz
from pathlib import Path

A4 = fitz.paper_rect("a4")          # 595 x 842
HEI = "C:/Windows/Fonts/simhei.ttf"
SON = "C:/Windows/Fonts/simsun.ttc"

def new_page(doc):
    return doc.new_page(width=A4.width, height=A4.height)

def center_text(page, y, text, size, font, color=(0,0,0)):
    """居中写一行字。宽度用 get_text_length 量。"""
    w = fitz.get_text_length(text, fontname="china-s", fontsize=size)
    page.insert_text(
        ((A4.width - w) / 2, y), text,
        fontsize=size, fontname="china-s", fontfile=font, color=color,
    )

def make_cover():
    doc = fitz.open()
    page = new_page(doc)
    center_text(page, 300, "期末复习全书", 32, HEI)
    center_text(page, 350, "十门课 · 速成与实战", 16, SON, (0.3,0.3,0.3))
    center_text(page, 700, "杜城", 14, SON)
    center_text(page, 730, "2026 年 11 月", 12, SON, (0.4,0.4,0.4))
    return doc

def make_toc_page(entries, page_no):
    """entries: [(章号, 标题, 印刷页码)]"""
    doc = fitz.open()
    page = new_page(doc)
    center_text(page, 80, "目　录", 20, HEI)
    y = 130
    for num, title, pg in entries:
        # 左：标题
        page.insert_text((72, y), f"第 {num} 章  {title}",
                         fontsize=11, fontname="china-ss", fontfile=SON)
        # 右：页码
        pg_w = fitz.get_text_length(str(pg), fontname="china-s", fontsize=11)
        page.insert_text((A4.width - 72 - pg_w, y), str(pg),
                         fontsize=11, fontname="china-s", fontfile=SON)
        # 中间点线
        title_w = fitz.get_text_length(f"第 {num} 章  {title}",
                                       fontname="china-ss", fontsize=11)
        dot_start = 72 + title_w + 6
        dot_end = A4.width - 72 - pg_w - 6
        x = dot_start
        while x < dot_end:
            page.insert_text((x, y), ".", fontsize=11,
                             fontname="china-s", fontfile=SON, color=(0.6,0.6,0.6))
            x += 4
        y += 26
    return doc

def make_divider(title, desc, index):
    """章节扉页"""
    doc = fitz.open()
    page = new_page(doc)
    center_text(page, 380, title, 24, HEI)
    center_text(page, 430, f"— 第 {index} 部分 —", 12, SON, (0.5,0.5,0.5))
    center_text(page, 470, desc, 11, SON, (0.3,0.3,0.3))
    return doc

# ---- 主流程 ----
def merge(pdf_list, out_path):
    """pdf_list: [(章节标题, 文件路径, 简介)]"""
    # 第一遍：只排正文，记录物理页
    tmp = fitz.open()
    marks = []          # [(标题, 起始物理页)]
    for i, (title, path, desc) in enumerate(pdf_list, 1):
        div = make_divider(title, desc, i)
        tmp.insert_pdf(div)
        marks.append((title, tmp.page_count + 1))   # 正文首页的物理页（1-based）
        src = fitz.open(path)
        tmp.insert_pdf(src)
        src.close()
        div.close()

    # 目录占几页：按每页 22 行估
    per_page = 22
    toc_pages = max(1, (len(pdf_list) + per_page - 1) // per_page)
    body_start = 1 + toc_pages + 1      # 封面1页 + 目录N页 + 正文从下一页开始

    # 第二遍：组装
    out = fitz.open()
    cover = make_cover()
    out.insert_pdf(cover)
    cover.close()

    # 目录（印刷页码 = 物理页 - body_start + 1）
    entries = [(i, t, p - body_start + 1) for i, (t, p) in enumerate(marks, 1)]
    for k in range(toc_pages):
        chunk = entries[k*per_page:(k+1)*per_page]
        pg = make_toc_page(chunk, k+1)
        out.insert_pdf(pg)
        pg.close()

    out.insert_pdf(tmp)
    tmp.close()

    # 书签
    toc = []
    for i, (t, p) in enumerate(marks, 1):
        toc.append([1, f"第 {i} 章  {t}", p])
    out.set_toc(toc)

    out.save(out_path, deflate=True, garbage=3)
    print(f"OK  {out.page_count} 页  ->  {out_path}")
    out.close()

if __name__ == "__main__":
    files = [
        ("概率论", "复习资料/考前冲刺/S1-概率论-速成大白话-1104.pdf", "速成讲义"),
        # ... 按需补
    ]
    merge(files, "复习资料/期末复习全书-杜城.pdf")
```

---

## 3 验证（必做，别跳）

跑完之后**三件事都要查**：

```python
import fitz
doc = fitz.open(out_path)

# ① 总页数
print("页数:", doc.page_count)

# ② 封面文字没变方块
print("封面:", doc[0].get_text()[:50])
# 应该能看到「期末复习全书」「杜城」，看到 □ 就是字体没生效

# ③ 目录第 3 页的页码翻过去对不对
toc = doc.get_toc()
print("书签:", toc[:5])
if len(toc) >= 3:
    chapter_page = toc[2][2]          # 第 3 个书签的物理页
    print("第3章实际内容:", doc[chapter_page-1].get_text()[:60])
    # 应该能看到对应的章节标题，不是别的章
```

**第 ③ 条是关键**：目录里写"第 3 章 第 45 页"，那 `doc[body_start + 45 - 1]` 翻过去必须就是第 3 章。

---

## 4 已踩过的坑（省你时间）

| 坑 | 现象 | 解法 |
|---|---|---|
| 不传 fontfile | 中文全是 □ | 必须给 `fontfile` |
| .ttc 报错 | `cannot open font` | 换 .ttf，或用 `fontname` 显式指定 |
| 页码差 1 | 目录写 45，翻过去是 44 | 物理页 vs 印刷页搞混了，`+1` 还是 `-1` 用上面公式 |
| 目录页数不够 | 21 个章节塞一页，挤成一坨 | 按每页 22 行算，超了自动分页 |
| 合并后文件巨大 | 400 MB | `save(..., deflate=True, garbage=3)` |
| 页面尺寸不一 | 有的 A4 有的 Letter | `insert_pdf` 会保留原尺寸，要统一就 `new_page` 手动 `show_pdf_page` |

---

## 5 规模参考

本机实测数据，用来估工作量：

- 77 份 PDF，合计 112 MB
- 平均每份 40~60 页
- 合并后约 **3000~4500 页**
- 保存耗时约 **2~5 分钟**（不是秒级，别以为卡死了）
- 输出文件约 **100~150 MB**（deflate 压缩后）

---

## 6 交付前最后检查

- [ ] 封面有署名
- [ ] 目录页码能对上（抽查 2~3 章）
- [ ] 书签在阅读器里能点
- [ ] 无中文乱码
- [ ] 章节之间有空页分隔，不是硬拼
- [ ] 文件大小合理（100~150 MB 正常，超过 300 MB 检查是否没压缩）

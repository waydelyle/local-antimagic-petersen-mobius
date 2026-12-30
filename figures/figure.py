"""Publication diagram. Requires Pillow and Arial or DejaVu Sans."""
import csv
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
WITNESS_DIR = SCRIPT_DIR.parent / "witnesses"

im = Image.new("RGB", (3360, 1560), "white")
d = ImageDraw.Draw(im)
navy = "#122941"
slate = "#435970"


def font(sz, b=False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial" + (" Bold" if b else "") + ".ttf",
        "DejaVuSans" + ("-Bold" if b else "") + ".ttf",
    ]
    for name in candidates:
        try:
            return ImageFont.truetype(name, sz)
        except OSError:
            pass
    raise RuntimeError("font not found")


def text(x, y, s, z, b=False, c=navy, anchor="mm"):
    d.text((x, y), str(s), font=font(z, b), fill=c, anchor=anchor)


def circle(x, y, r, c):
    d.ellipse((x - r, y - r, x + r, y + r), fill=c)


def line(a, b, col="#75869A", width=5):
    d.line([a, b], fill=col, width=width)


def polar(x, y, r, i, n):
    a = 2 * math.pi * i / n - math.pi / 2
    return (x + r * math.cos(a), y + r * math.sin(a))


def draw_title_with_sub(cx, cy, prefix, sub, size=48):
    f_main = font(size, True)
    f_sub = font(int(size * 0.65), True)
    w_main = d.textlength(prefix, font=f_main)
    w_sub = d.textlength(sub, font=f_sub)
    x0 = cx - (w_main + w_sub) / 2
    d.text((x0, cy), prefix, font=f_main, fill=navy, anchor="lm")
    d.text((x0 + w_main + 1, cy + size * 0.22), sub, font=f_sub, fill=navy, anchor="lm")


text(85, 91, "Exact local antimagic labelings of three cubic graphs", 70, True, anchor="lm")
text(
    85,
    178,
    "Edge labels run from 1 to |E|. Each colored vertex displays the sum of its three incident edge labels.",
    40,
    False,
    slate,
    "lm",
)
line((85, 244), (3275, 244), navy, 4)

panels = [
    (5, "small_5_4.csv", "Petersen   P(5,2)", None),
    (6, "small_6_4.csv", "D\u00fcrer   P(6,2)", None),
    (8, "M8_0.csv", "M\u00f6bius ladder   M", "16"),
]

for j, (n, name, title, sub) in enumerate(panels):
    x, y = 580 + j * 1100, 828
    if j:
        line((x - 550, 295), (x - 550, 1420), "#DDE4E9", 3)
    edges = [tuple(map(int, row)) for row in list(csv.reader(open(WITNESS_DIR / name, newline="")))[1:]]
    sums = [sum(w for a, b, w in edges if v in (a, b)) for v in range(2 * n)]
    weights = sorted(set(sums))
    colors = dict(zip(weights, ["#18588E", "#03766D", "#AA4717", "#754583"]))
    if sub is None:
        text(x, 315, title, 48, True)
    else:
        draw_title_with_sub(x, 315, title, sub, 48)
    pts = [
        polar(x, y, 415, i, 2 * n) if j == 2 else polar(x, y, 415 if i < n else 225, i % n, n)
        for i in range(2 * n)
    ]
    for a, b, w in edges:
        line(pts[a], pts[b])
    for a, b, w in edges:
        t = 0.5
        if j == 2 and b - a == n:
            t = 0.245
        if j != 2 and a >= n:
            t = 0.5
        u, v = [(1 - t) * p + t * q for p, q in zip(pts[a], pts[b])]
        circle(u, v, 28, "white")
        text(u, v, w, 36, True)
    for i, (u, v) in enumerate(pts):
        circle(u, v, 42, "white")
        circle(u, v, 37, colors[sums[i]])
        text(u, v, sums[i], 36, True, "white")
    text(x, 1350, f"{len(weights)} weights   /   {len(edges)} edges", 40, True)
    text(
        x,
        1413,
        "Counts by weight     " + "     ".join(f"{s} \u00d7 {sums.count(s)}" for s in weights),
        32,
        False,
        slate,
    )

line((85, 1475), (3275, 1475), "#DDE4E9", 3)
text(85, 1517, "Exact edge-only local antimagic certificates (witnesses/small_5_4.csv, small_6_4.csv, M8_0.csv)", 28, True, slate, "lm")
text(3275, 1517, "Crossings without a colored vertex are not incidences.", 28, False, slate, "rm")
im.save(SCRIPT_DIR / "diagnostic.png", dpi=(300, 300))

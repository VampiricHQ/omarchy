"""Vampiric • Grok Bot. Original pixel animation on a 32-cell grid.
uv run --with pillow==13.0.0 python nocturne.py OUTPUT [name ...]
"""

import sys
from itertools import groupby
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

names = [
    "dot",
    "admin",
    "clients",
    "studio",
    "content",
    "support",
    "coach",
    "hobbies",
    "chief-of-staff",
    "drill",
    "study",
    "talk",
    "goal",
]
colors = dict(
    zip(
        "knbdvlewcsaprmgyotufijh",
        [
            "151323",
            "262337",
            "38324f",
            "554378",
            "9063d4",
            "bd93f9",
            "ddc5ff",
            "f8f8f2",
            "8be9fd",
            "418ac4",
            "75ffcc",
            "ff79c6",
            "e94489",
            "983668",
            "50c8ad",
            "f1fa8c",
            "ffb86c",
            "3a5a87",
            "62b4ff",
            "ffacdb",
            "e7dcff",
            "a5abdc",
            "f65469",
        ],
        strict=True,
    )
)
# shade, midtone, highlight, glint
themes = {
    "dot": "dvle",
    "admin": "tgac",
    "clients": "mrow",
    "studio": "tsuc",
    "content": "dvle",
    "support": "mrpf",
    "coach": "mhhf",
    "hobbies": "royw",
    "chief-of-staff": "vlew",
}


def pose(name, n):
    n = n % 80
    team = name in ["coach", "study", "talk", "goal", "drill"]
    role = "coach" if team else name
    shadow, mid, lite, shine = themes[role]
    phase = names.index(name) * 3
    t = 2 * pi * n / 80
    img = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(img)

    def shade(c):
        return "#" + colors[c]

    def r(x, y, X, Y, c):
        d.rectangle((x, y, X, Y), shade(c))

    def px(x, y, c):
        r(x, y, x, y, c)

    def line(x, y, X, Y, c):
        d.line((x, y, X, Y), fill=shade(c))

    def shape(x, y, rows, flip=False):
        for j, row in enumerate(rows.split("/")):
            for i, v in enumerate(row):
                if v != ".":
                    px(x - i if flip else x + i, y + j, v)

    def star(x, y, c="c", s=2):
        if s <= 0:
            return
        if s == 1:
            px(x, y, c)
            return
        r(x, y - s, x, y + s, c)
        r(x - s + 1, y, x + s - 1, y, c)
        if s > 1:
            px(x, y, "w")

    def roundbox(x, y, X, Y, c):
        r(x + 1, y, X - 1, Y, c)
        r(x, y + 1, X, Y - 1, c)

    def pulse(a, b, cycle=n):
        return sin(pi * (cycle - a) / (b - a)) ** 2 if a < cycle < b else 0.0

    bob = -round(0.78 * sin(2 * t))
    y = 14 + bob
    # A joint at each inner fold fixes the wing to the shoulder through the flight.
    if not team:
        for flip in (False, True):
            tip = round(2.6 * sin(4 * t + 0.5) + 0.75 * sin(2 * t))
            x0 = 30 if flip else 1
            for u, (top, base) in enumerate(
                [(0, 4), (0, 7), (1, 6), (1, 7), (2, 10), (3, 9), (4, 10), (5, 11)]
            ):
                x = x0 - u if flip else x0 + u
                a = y - 6 + top - round(tip * (1 - u / 8))
                b = y - 6 + base - round(tip * (1 - u / 8))
                r(x, a, x, b, "k")
                if u > 0:
                    r(x, a + 1, x, b - 1, "v" if u < 4 else "d")
                    px(x, a + 1, "e" if u < 3 else "l")
                    if 2 <= u <= 4:
                        r(x, a + 3, x, b - 1, "d")
                    if u in (1, 3, 4):
                        r(x, a + 2, x, a + 3, "p")
                    if u == 2:
                        px(x, a + 2, "f")
    # Velvet collar and faceted clasp.
    shape(
        7,
        y + 6,
        "..kkkkkkkkkkkkkk../.kmrrmmkkkkmmrrmk./.krpprmmmmmmrpprk./.kpmrrrmmmmrrrmpk./.kmbbdrpkkprdbbmk./kkbbbdkkppkkdbbbkk/kbbbdkkpwwpkkdbbbk/kdkkk.krpprk.kkkkk/k.....kkrmkk.....k/.......kkkk.......",
    )
    # Sculpt the hood, with distinct facets on each cheek.
    top = [4, 6, 8, 9, 10, 10, 11, 11, 11, 11, 11, 11, 10, 10, 9, 9, 8, 6, 4]
    if role == "clients":
        top = [1, 3, 5, 6, 7, 8, 9, 10, 10, 11, 11, 11, 11, 11, 10, 10, 9, 7, 5]
    if role == "admin":
        top = [5, 7, 8, 9, 10, 11, 11, 11, 11, 11, 11, 11, 11, 11, 10, 9, 8, 6, 4]
    for j, rad in enumerate(top):
        rad = min(rad, 10)
        a, b = 16 - rad, 15 + rad
        Y = y - 10 + j
        r(a, Y, b, Y, "k")
        if not j or j == 18:
            continue
        r(a + 1, Y, b - 1, Y, shadow)
        if j < 16:
            r(a + 1, Y, b - 2, Y, mid)
        if j < 13:
            r(a + 1, Y, b - 3, Y, lite)
        if j < 10:
            r(a + 1, Y, min(a + 2, b - 2), Y, shine)
        if j == 1:
            r(a + 1, Y, b - 2, Y, shine)
        if j >= 11 and j <= 15:
            px(a + 1, Y, lite)
        if j == 16:
            r(a + 2, Y, b - 2, Y, mid)
    # Two little bat ears, with an illuminated inner edge.
    if role in ["dot", "support", "content", "admin"]:
        for f in (False, True):
            ear = (
                "kk......"
                + "/kLkk..../kSHLkk../kSMMLLk./kMRRMLLk/kMRpRMLL/.kMrrMLL/..kMMLL."
            )
            ear = ear.translate(
                str.maketrans("LSHMR", lite + shine + shine + mid + shadow)
            )
            shape(7 if not f else 24, y - 12 if role != "admin" else y - 11, ear, f)
    if role == "studio":
        shape(
            7,
            y - 11,
            "kkk....kkkk....kkk/kck....kcck....kuk/kukkkkkkuukkkkkksk/kucuuuuuuuuuuuussk/ksuuuuuuuuuuuuustk/ksttsttsttsttstttk",
        )
        for x in (9, 14, 20):
            r(x, y - 8, x + 1, y - 8, "w" if 18 < n < 49 else "t")
    if role == "clients":
        shape(11, y - 12, "....kk..../...kywk.../..kyyyok../.kywooork./kywooorrmk")
    if role == "hobbies":
        shape(
            8,
            y - 12,
            "......kkk......./.....kywyk....../....kywyyyk...../...kywyyyyok..../.kkywyyyyyyokkk./kyyyyyyyyyyyyook",
        )
        for f in (False, True):
            shape(
                2 if not f else 29,
                y - 6,
                "...kkkkk/kkkyyyyy/kyyyyyyy/.koyyyyy/..koyyyy/...korry",
                f,
            )
    if role == "chief-of-staff":
        shape(
            7,
            y - 12,
            "kk......kk......kk/kok....kyyk....kyk/kyok..kywwyk..kyok/kyyokkyyppyykkyyok/koyyyoypwwpyoyyyok/.kooooooppooooook./.kkkkkkkkkkkkkkkk.",
        )
    if role == "content":
        shape(
            6,
            y - 10,
            "...kkkkkkk/..kwwwwwk./.kwwk..k../.kwk....../.kwk....k./.kwwkkkwk./..kwwwwk../...kkkk...",
        )
    # Dark inner face. Broad, clean areas keep the eyes readable in the tray.
    for j, rad in enumerate([4, 7, 8, 9, 9, 9, 9, 9, 9, 8, 7, 5]):
        a, b = 16 - rad, 15 + rad
        Y = y - 5 + j
        r(a, Y, b, Y, "k")
        if 0 < j < 10:
            r(a + 1, Y, b - 1, Y, "n")
            if j <= 2:
                r(a + 2, Y, b - 2, Y, "b")
    if role == "support":
        for f in (False, True):
            shape(
                3 if not f else 28,
                y - 4,
                ".kkkk/kellk/kcpvk/kwpvk/kcpvk/ksrvk/ksvvk/.kkk.",
                f,
            )
        shape(21, y + 4, ".....kk/....kck/kkkkcck/kwwckk./.kkk...")
    if team:
        # Striped tuque and bat crest.
        for j, rad in enumerate([3, 6, 8, 9, 10, 11, 11, 12, 12, 12, 12, 11]):
            if j == 0:
                continue
            Y = y - 13 + j
            a, b = 16 - rad, 15 + rad
            r(a, Y, b, Y, "k")
            if 0 < j < 11:
                r(a + 1, Y, b - 1, Y, "m" if j < 7 else "j")
                if j != 6:
                    r(a + 1, Y, b - 3, Y, "h" if j < 6 else "w")
                if j < 5:
                    r(a + 1, Y, a + 2, Y, "f")
        shape(13, y - 12, ".kkkk./kwwwik/kwijjk/.kkkk.")
        shape(10, y - 7, "kk.......kk/.khk.k.khk./..khhhhkk../...krhrk.../....kkk....")
        y += 2
    # Tilted pair, one tick apart. Glances track the prop.
    happy = pulse(33, 68) > 0.43
    look = (
        round(pulse(7, 38)) if role not in ("dot", "support") else -round(pulse(9, 34))
    )
    if role == "content" and 12 <= n < 46:
        look = round((n - 28) / 15)
    for side, x in enumerate((10, 18)):
        j = (n + side + phase % 7) % 80
        close = min(abs(j - 12), abs(j - 64))
        X = x + look
        Y = y - 3 - side
        if team:
            Y = y - 3
        ec = "c" if role in ("studio", "admin", "content", "coach") else "p"
        if (name == "dot" and side and 35 < n < 45) or close < 2:
            shape(X, Y + 2, ".EEE/EE..".replace("E", ec))
        elif happy and name not in ("dot", "drill", "study", "chief-of-staff"):
            shape(X, Y + 1, ".EE./EWEE/E..E".replace("W", "w").replace("E", ec))
        else:
            shape(
                X,
                Y,
                "wE../wEE./.EE./..E.".replace("E", ec)
                if close > 2
                else "..../.EE./.EE./..E.".replace("E", ec),
            )
    for x in (8, 21):
        r(
            x,
            y + 1,
            x + 1,
            y + 1,
            "r" if role in ("support", "dot", "coach", "hobbies") else "m",
        )
    # White fangs and a raspberry tongue.
    shape(13, y + 2, "wwwwww/.w..w.")
    if happy or (name == "talk" and n % 12 < 6):
        shape(13, y + 2, "wwwwww/.wkkw./..pp..")
    if team:
        y -= 2
    elif role in ("dot", "admin", "support"):
        star(15, y - 7, "c" if role != "admin" else "y", 2 + int(32 < n < 40))
    if name == "dot":
        star(3, 4, "c", 2 + round(pulse(0, 32)))
        star(27, 22, "p", 2 + round(pulse(41, 70)))
        if 35 < n < 54:
            shape(26, 5 - (n - 35) // 7, "p.p/ppp/.r.")
    elif name == "admin":
        # A coin turns edge-on, waves of light cross the keypad.
        yy = 21 - round(4 * pulse(12, 39))
        width = round(3 * abs(cos(t * 2)))
        roundbox(7 - max(1, width), yy, 7 + max(1, width), yy + 6, "k")
        r(7 - max(0, width - 1), yy + 1, 7 + max(0, width - 1), yy + 5, "o")
        if width >= 2:
            shape(6, yy + 1, ".w./ywy/yoy/yoy/.y.")
        shape(
            18,
            18,
            ".kkkkkkkkk./klllllllldk/klkkkkkkkdk/klkacccckdk/klkkkkkkkdk/klvvvvvvvdk/klwwiwwipdk/kljjijjirdk/klvvvvvvvdk/klwwiwwipdk/kljjijjirdk/.kkkkkkkkk.",
        )
        xx = 20 + (n // 5 % 3) * 3
        if 5 < n < 45:
            r(xx, 24, xx + 1, 25, "y")
        if 38 < n < 64:
            shape(21, 20, "....a/...a./a.a../.a...")
    elif name == "clients":
        yy = 20 - round(2 * pulse(21, 42))
        shape(
            15,
            yy,
            "....kkkkkkk..../....kwwwiwk..../.kkkkkkkkkkkkk./kelllllllllvvvk/klvvvvvvvvvvvdk/klvvvvvvvvvvvdk/kkkddkyyykddkkk/kddddkywokddddk/kbbbbkkkkkbbbbk/.kkkkkkkkkkkkk.",
        )
        if 13 < n < 38:
            shape(18, yy - 3, "kkkkkkkkk/kwwwwwwik/kwsssswik/kwwwwwwik/kkkkkkkkk")
        star(5, 4, "c", 2 + round(pulse(42, 65)))
    elif name == "studio":
        shape(
            15,
            19,
            ".kkkkkkkkkkkkk./kcccccccccccssk/ksksssssssssusk/kkkkkkkkkkkkkkk/klbbbbbbbbbbbdk/klbaabbppbbbbdk/klbbbbbbbbbcbdk/klbccccbbbbbbdk/klbbbbbbbbbbbdk/.kkkkkkkkkkkkk.",
        )
        if 24 < n < 56:
            r(18, 24, 24, 24, "p")
        shape(
            23 - round(3 * pulse(9, 43)),
            23 - round(2 * pulse(11, 41)),
            "kk..../kwk.../kwwk../kwwwk./kwwwwk/kwkkkk/kk....",
        )
    elif name == "content":
        shape(
            7,
            21,
            ".kkkkkkkkkkkkk./kwwwwwwwwwwwwik/kwwwwwwwwwwwwik/kwwwwwwwwwwwwik/kwwwwwwwwwwwwik/kwwwwwwwwwwwwik/kwwwwwwwwwwwwik/kijjjjjjjjjjjjk/.kkkkkkkkkkkkk.",
        )
        step = round(9 * pulse(3, 63))
        r(10, 26, 17, 26, "j")
        for i in range(step + 1):
            px(10 + i, 24 + i % 2, "d")
        shape(
            11 + step,
            17,
            ".......kk/......kwk/.....kwpk/....kwppk/...kwppk./..kwprk../..kprk.../.kykk..../kkk......",
        )
        star(27, 4, "c", 2 + round(pulse(32, 61)))
    elif name == "support":
        for start, x in [(0, 24), (27, 2)]:
            if start <= n < start + 40:
                shape(x, 4 - (n - start) // 12, ".p..p./pfpppp/pppppr/.pppr./..pr..")
        for idx in range(5):
            height = 1 + round((1.1 + 0.95 * sin(5 * t + idx * 1.7)) * pulse(5, 65))
            r(
                11 + idx * 2,
                26 - height,
                11 + idx * 2,
                26 + height,
                "c" if idx % 2 else "p",
            )
    elif name == "hobbies":
        shape(
            13,
            21,
            ".kkkkkkk./kpiiiiiik/kpkkkklik/kpklklkik/kpklllkik/kpkkkklik/kpiiiiiik/.kkkkkkk.",
        )
        shape(
            19,
            19 - round(2 * pulse(12, 49)),
            ".kkkkkkkk./kwwwwwwwik/kwppwwpwik/kwppwppwik/kwwppppwik/kwwwppwwik/kwwwwwwwik/kiiiiiiiik/.kkkkkkkk.",
        )
        star(4, 23, "c", 2 + round(pulse(34, 64)))
    elif name == "chief-of-staff":
        r(15, 21, 16, 26, "w")
        r(6, 24, 25, 24, "w")
        for j, x in enumerate((4, 13, 22)):
            h = round(pulse(j * 15 + 1, j * 15 + 29) * 2)
            r(x + 2, 24, x + 2, 26, "w")
            shape(
                x,
                25 - h,
                ".kkkk./kLLLLk/kWLLWk/kMMMMk/.kkkk.".replace("L", "acp"[j])
                .replace("M", "gsr"[j])
                .replace("W", "w"),
            )
        star(3, 4, "y", 2 + round(pulse(48, 70)))
    elif name == "coach":
        shape(
            13, 22, ".kkkkkkkkkk./kwccccwwcck./kwjjjkkkkkk./kijjjk....../.kkkk......."
        )
        if 5 < n < 20 or 26 < n < 45:
            shape(25, 19, "..c../.c.../...../.ccc./...../.c.../..c..")
    elif name == "study":
        shape(
            7,
            21,
            ".kkkkkkk..kkkkkkk./kwwwwwwwkkwwwwwwwk/kwjjjjjwijkwjjjjjk/kwjjjjjwijkwjjjjjk/kwwwwwwwijkwwwwwwk/kwjjjjjwijkwjjjjjk/kwwwwwwwijkwwwwwwk/khhhhhhhrrhhhhhhhk/.kkkkkkkkkkkkkkkk.",
        )
        if 14 < n < 46:
            u = round(6 * cos((n - 14) * pi / 32))
            for j in range(abs(u) + 1):
                x = 16 + j * (1 if u > 0 else -1)
                r(x, 21 - j // 3, x, 27 - j // 3, "w" if u > 0 else "i")
    elif name == "drill":
        shape(
            15,
            20,
            ".kkkkkkkkkkkkk./kbbbbwwwwwbbbbk/kwwwwwwwwwwwwik/kwhwhwwwwwwwwik/kwwhwwwwwwwwwik/kwhwhwwwwwwwwik/kwwwwwwwwwwwwik/kwwwwwwwwwwwwik/kiiiiiiiiiiiiik/.kkkkkkkkkkkkk.",
        )
        for j in range(round(7 * pulse(0, 74)) + 1):
            px(19 + j, 26 - j // 2, "s")
        if 24 < n < 52:
            shape(24, 23, "sss/..s/..s")
    elif name == "talk":
        shape(
            20,
            2,
            ".kkkkkkkk./kwwwwwwwik/kwwwwwwwik/kwwwwwwwik/kwwwwwwwik/kwiiiiiikk/kwkkkkkk../kk........",
        )
        for j in range(3):
            if (n + 21) % 40 > j * 7:
                px(22 + 2 * j, 5, "r")
    elif name == "goal":
        shape(
            10,
            22 - round(2 * pulse(15, 58)),
            "kkkkkkkkkkkk/koyywwyyyyok/kkoyyyyyookk/..kooyyook../...kkyykk.../....kook..../..kkkyykkk../..kyyyyook../..kkkkkkkk..",
        )
        for i, x in enumerate((3, 28, 7, 24, 3, 28)):
            u = (n + i * 7) % 40
            if u < 33:
                star(
                    x,
                    3 + u * 2 // 3 if i not in [2, 3] else 3 + u // 8,
                    "ypac"[i % 4],
                    1 + int(6 < u < 24),
                )
    return img


def svg(im, title):
    paths = {}
    for y in range(32):
        x = 0
        for col, group in groupby(im.crop((0, y, 32, y + 1)).get_flattened_data()):
            width = len(list(group))
            if col[3]:
                paths.setdefault("#" + bytes(col[:3]).hex(), []).append(
                    f"M{x} {y}h{width}v1h-{width}z"
                )
            x += width
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="256" height="256" shape-rendering="crispEdges"><title>{title}</title>'
        + "".join(f'<path fill="{col}" d="{"".join(d)}"/>' for col, d in paths.items())
        + "</svg>\n"
    )


def export(name, out):
    frames = [pose(name, n) for n in range(80)]
    assert frames[0].tobytes() == pose(name, 80).tobytes()
    (out / (name + ".svg")).write_text(
        svg(frames[0], name.title().replace("-Of-", " of "))
    )
    for size, folder in [(256, out), (1024, out / "1024")]:
        folder.mkdir(exist_ok=True)

        def scaled(size=size):
            for frame in frames:
                yield frame.resize((size, size), Image.Resampling.NEAREST)

        seq = scaled()
        first = next(seq)
        first.save(folder / (name + ".png"))
        first.save(
            folder / (name + ".gif"),
            save_all=True,
            append_images=seq,
            loop=0,
            disposal=2,
            duration=50,
            optimize=True,
        )


if __name__ == "__main__":
    output = Path(sys.argv[1])
    output.mkdir(exist_ok=True)
    for name in sys.argv[2:] or names:
        print(name, flush=True)
        export(name, output)

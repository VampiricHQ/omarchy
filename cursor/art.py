"""Original 24-pixel artwork. All coordinates are logical pixels, origin at top left."""

from math import atan2, hypot, tau

# Night outline, pearl rim, lilac fold, pink edge and cyan focus.
PALETTE = {
    ".": "00000000",
    "#": "181323",
    "W": "F8F8F2",
    "H": "E2CCFF",
    "L": "BD93F9",
    "V": "8961CF",
    "D": "5E409E",
    "B": "362859",
    "N": "282A36",
    "P": "FF79C6",
    "R": "C74D98",
    "C": "8BE9FD",
    "T": "3AA6BA",
    "G": "50FA7B",
    "Y": "F1FA8C",
    "O": "FFB86C",
    "F": "FF5555",
}


def pointer(mini=False):
    # A translucent-looking two-facet crystal with a dark heel and pink seam.
    pixels = {}
    height, peak, heel = (14, 9, 6) if mini else (20, 12, 9)
    for y in range(height):
        start = round(heel * max(0, y - height + 5) / 4)
        end = min(y, round(peak - (peak - heel) * (y - peak) / (height - 1 - peak)))
        for x in range(start, end + 1):
            colour = "L" if x * 2 <= y else "V"
            if x + y in (6, 7, 10) and x * 2 <= y:
                colour = "H"
            if x == end:
                colour = "W" if y < 7 else "P"
            if x == 0:
                colour = "W" if y < 8 else "H"
            if y + 1 >= height - 4 + x / 2:
                colour = "D" if x < end else "R"
            pixels[2 + x, 2 + y] = colour
    return pixels


def outline(pixels):
    expanded = {
        (x + dx, y + dy): "#" for x, y in pixels for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
    }
    return expanded | pixels


def rect(x, y, w, h, colour):
    return {(x + i, y + j): colour for i in range(w) for j in range(h)}


def turn(pixels, times):
    for _ in range(times):
        pixels = {(23 - y, x): v for (x, y), v in pixels.items()}
    return pixels


def hand(kind):
    # The cuff is a narrow pink ribbon. Four fingers hinge at a common palm.
    fingers = {"pointer": (2, 8, 9, 10), "grab": (5, 3, 4, 6), "grabbing": (8, 7, 8, 9)}[kind]
    x = 8 if kind == "pointer" else 6
    palm = rect(x, 12, 12, 5, "L") | rect(x + 1, 17, 10, 1, "V")
    for i, y in enumerate(fingers):
        u = x + 3 * i
        palm.update(rect(u, y, 2, 13 - y, "H"))
        palm.update(rect(u + 2, y + 1, 1, 11 - y, "V"))
        palm[u, y] = "W"
        if kind == "grabbing":
            palm.update(rect(u, 11, 2, 1, "D"))
    for i in range(5):
        palm.update(rect(x - 4 + i, 10 + i, 3, 3, "H" if i < 2 else "L"))
    return palm | rect(x + 2, 18, 8, 2, "P") | rect(x + 4, 19, 6, 1, "R")


def ring(cx, cy, radius, phase):
    ring = {}
    for y in range(24):
        for x in range(24):
            d = hypot(x - cx, y - cy)
            if radius * 0.56 <= d <= radius:
                angle = atan2(y - cy, x - cx) / tau
                ring[x, y] = "PVLLHCCHWWPP"[int((12 * angle - phase) % 12)]
    return ring


def badge(name):
    tone, symbol = {
        "copy": ("G", "..#.. ..#.. ##### ..#.. ..#.."),
        "alias": ("L", ".#### ...## ..#.# .#... #...."),
        "context-menu": ("C", "##### ..... ##### ..... #####"),
        "help": ("Y", ".###. ....# ..##. ..... ..#.."),
        "no-drop": ("F", "#.... .#... ..#.. ...#. ....#"),
    }[name]
    disk = {
        (x, y): tone for y in range(12, 23) for x in range(12, 23) if hypot(x - 17, y - 17) <= 5.25
    }
    return disk | {
        (15 + x, 15 + y): "#"
        for y, row in enumerate(symbol.split())
        for x, ink in enumerate(row)
        if ink == "#"
    }


def head(diagonal=False):
    if diagonal:
        return {
            (4 + x, 4 + y): "H" if x * y == 0 else "L" if x > y else "V"
            for x in range(8)
            for y in range(8 - x)
        }
    return {
        (x, y): "H" if x <= 10 else "L" if x == 11 else "V"
        for y in range(2, 8)
        for x in range(6, 18)
        if abs(x - 11.5) <= (y - 1) * 0.8
    }


def draw(name, phase):
    if name == "left_ptr":
        return pointer()
    if name == "right_ptr":
        return {(23 - x, y): col for (x, y), col in pointer().items()}
    if name == "center_ptr":
        return {
            (x, y): "H" if x < 11 else "P" if x == 11 else "V"
            for y in range(2, 21)
            for x in range(6, 18)
            if abs(x - 11.5) <= (10 - abs(11 - y)) * 0.6
        }
    if name == "wait":
        return ring(11.5, 11.5, 9.5, phase)
    if name == "progress":
        return outline(pointer(True)) | outline(ring(17.5, 17.5, 4.9, phase))
    if name in ("copy", "context-menu", "alias", "help", "no-drop"):
        return outline(pointer(True)) | outline(badge(name))
    if name in ("grab", "grabbing", "pointer"):
        return hand(name)
    if name in ("text", "vertical-text"):
        beam = rect(11, 3, 1, 18, "W") | rect(12, 3, 1, 18, "P")
        for y in (3, 19):
            beam.update(rect(8, y, 8, 1, "H") | rect(8, y + 1, 8, 1, "V"))
        return turn(beam, name == "vertical-text")
    if name in ("cell", "crosshair"):
        plus = rect(11, 2, 2, 7 if name == "crosshair" else 10, "H")
        out = rect(11, 11, 2, 2, "P" if name == "crosshair" else "C")
        for k in range(4):
            out.update(turn(plus, k))
        return out
    if name in ("zoom-in", "zoom-out"):
        glass = {
            (x, y): ("C" if x + y < 17 else "T") if hypot(x - 9, y - 9) > 5 else "N"
            for y in range(2, 17)
            for x in range(2, 17)
            if hypot(x - 9, y - 9) <= 7
        }
        handle = {
            (x + i, x + j): "P" if i > j else "V"
            for x in range(13, 20)
            for i in range(3)
            for j in range(3)
        }
        if name == "zoom-in":
            glass.update(rect(9, 6, 1, 7, "W"))
        return handle | glass | rect(6, 9, 7, 1, "W")
    if name == "not-allowed":
        return {
            (x, y): "F" if x + y > 17 else "P"
            for x in range(2, 22)
            for y in range(2, 22)
            if 6.8 <= hypot(x - 11.5, y - 11.5) < 10 or (abs(x + y - 23) <= 2 and abs(x - y) < 14)
        }
    if name == "X_cursor":
        slash = {(x, y): "P" for x in range(4, 20) for y in range(4, 20) if abs(x - y) < 3}
        return slash | {(23 - x, y): "L" for x, y in slash}
    mode = name.split("-")[0]
    if mode in ("n", "e", "s", "w"):
        return turn(
            rect(4, 3, 16, 2, "P")
            | {(x, y + 5): v for (x, y), v in head().items()}
            | rect(11, 12, 2, 6, "H"),
            "nesw".index(mode),
        )
    if mode in ("nw", "ne", "se", "sw"):
        arrow = {(x + 4, y + 4): v for (x, y), v in head(True).items()}
        return turn(
            rect(4, 4, 12, 2, "P") | rect(4, 4, 2, 12, "P") | {(3, 4): "H"} | arrow,
            ["nw", "ne", "se", "sw"].index(mode),
        )
    direction = head(mode in ("nwse", "nesw"))
    ends = direction | turn(direction, 2)
    if mode == "move":
        ends.update(turn(ends, 1))
    if mode in ("row", "col"):
        ends.update(rect(3, 11, 18, 2, "P"))
    else:
        ends.update(rect(10, 10, 4, 4, "P"))
    return turn(ends, mode in ("ew", "col", "nesw"))


def frame(name, phase):
    pixels = draw(name, phase)
    if name not in ("copy", "context-menu", "alias", "help", "no-drop", "progress"):
        pixels = outline(pixels)
    assert all(0 <= x < 24 and 0 <= y < 24 for x, y in pixels), name
    return [pixels.get((x, y), ".") for y in range(24) for x in range(24)]

# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2", "Pillow>=11"]
# ///
"""The Vault. A pixel-art dolly through the Hemocortex server hall."""

import sys
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from math import acos, cos, sin, tau
from multiprocessing import get_context
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageSequence

sys.dont_write_bytecode = True
from render import BASE, FPS, FRAMES, PIXEL, ZOOM, encode

NAME = "10-vault"
DARK = "#090921"
PINK = "#ff589d"
CYAN = "#79eafa"
GOLD = "#ffb580"
SIDES = (-1, 1)


@cache
def beacon():
    """Expand variable WebP hold times onto the wallpaper timeline."""
    poses = []
    elapsed = 0
    with Image.open(BASE / "logo/marks/hemocortex-animated.webp") as loop:
        for pose in ImageSequence.Iterator(loop):
            rgba = pose.convert("RGBA")
            elapsed += pose.info["duration"]
            poses += [rgba] * (round(elapsed * FPS / 1000) - len(poses))
    return poses


class Hall:
    """World axes are across the aisle, up and along the aisle, in metres."""

    def __init__(self, i, portrait):
        self.i = i
        self.t = tau * (i % FRAMES) / FRAMES
        self.forward = 1.68 * (1 - cos(self.t))
        self.eye = 1.8 + 0.06 * sin(self.t)
        self.w, self.h = (540, 960) if portrait else (960, 540)
        self.f = 645 if portrait else 495
        self.cx, self.cy = self.w // 2, (627 if portrait else 334)
        self.im = Image.new("RGB", (self.w, self.h), "#100e29")
        self.draw = ImageDraw.Draw(self.im)
        self.lights = []

    def xy(self, x, y, z):
        k = self.f / (z - self.forward)
        return round(self.cx + x * k), round(self.cy + (self.eye - y) * k)

    def face(self, points, color):
        self.draw.polygon([self.xy(*p) for p in points], color)

    def line(self, points, color, width=1):
        self.draw.line([self.xy(*p) for p in points], color, width)

    def panel(self, x1, y1, x2, y2, z, color):
        self.face([(x1, y1, z), (x1, y2, z), (x2, y2, z), (x2, y1, z)], color)

    def glow(self, x, y, z, radius, color):
        px, py = self.xy(x, y, z)
        self.lights.append((px, py, round(radius * self.f / (z - self.forward)), color))

    def rose(self):
        """Foils, circular leadwork and the crest set in the eastern window."""
        x, y = self.xy(0, 8.12, 24)
        r = 3.23 * self.f / (24 - self.forward)

        def disc(k, color, cx=x, cy=y):
            radius = round(k * r)
            self.draw.ellipse(
                (cx - radius, cy - radius, cx + radius, cy + radius), color
            )

        def polar(angle, k):
            return round(x + k * r * cos(angle)), round(y + k * r * sin(angle))

        for k, color in (
            (1.11, "#120e2d"),
            (1.06, "#603059"),
            (1.03, "#bb567f"),
            (1.01, DARK),
            (0.98, PINK),
            (0.95, "#491443"),
        ):
            disc(k, color)
        for j in range(24):
            a = j * tau / 24
            inner = "#ca4581" if j % 2 else "#7e50c8"
            self.draw.polygon(
                [
                    polar(a, 0.54),
                    polar(a - 0.102, 0.806),
                    polar(a, 0.95),
                    polar(a + 0.102, 0.806),
                ],
                inner,
                DARK,
            )
            self.draw.polygon(
                [
                    polar(a, 0.63),
                    polar(a - 0.05, 0.806),
                    polar(a, 0.88),
                    polar(a + 0.05, 0.806),
                ],
                "#ffaa91" if j % 2 else "#78ccef",
            )
            disc(0.043, DARK, *polar(a + tau / 48, 0.882))
            disc(0.024, CYAN, *polar(a + tau / 48, 0.882))
        for j in range(12):
            a = (j + 0.5) * tau / 12
            for k, color in (
                (0.156, DARK),
                (0.124, "#ad4478"),
                (0.093, "#8a2767"),
                (0.052, "#ffd1d0"),
            ):
                disc(k, color, *polar(a, 0.598))
        for k, color in (
            (0.581, DARK),
            (0.550, "#ef84be"),
            (0.526, "#220f34"),
            (0.488, "#110e2b"),
        ):
            disc(k, color)
        size = round(0.85 * r)
        crest = beacon()[self.i % len(beacon())].resize(
            (size, size), Image.Resampling.LANCZOS
        )
        self.im.paste(crest, (x - size // 2, y - size // 2), crest)
        self.glow(0, 8.12, 24, 6.9, (12, 3, 9))

    def window(self, x, base, height, width, z, tint):
        """Pointed lancet with paired inner lights and a quatrefoil."""
        for scale, shade in (
            (1.23, "#090820"),
            (1.12, "#853868"),
            (1.06, "#24102f"),
            (0.97, tint),
            (0.79, "#541b57"),
            (0.70, "#a3629f"),
        ):
            w = width * scale
            top = base + height + (scale - 1) * width
            self.face(
                [
                    (x + w * a, top - b * w, z)
                    for a, b in (
                        (-1, 1.49),
                        (-0.88, 0.96),
                        (-0.52, 0.44),
                        (0, 0),
                        (0.52, 0.44),
                        (0.88, 0.96),
                        (1, 1.49),
                    )
                ]
                + [(x + w, base, z), (x - w, base, z)],
                shade,
            )
        self.line([(x, base, z), (x, base + height - width * 1.4, z)], "#541746")
        for j in range(1, 6):
            y = base + j * (height - 1.1 * width) / 6
            self.line([(x - 0.72 * width, y, z), (x + 0.72 * width, y, z)], "#782255")
        self.glow(x, base + 0.48 * height, z, height * 0.64, (20, 4, 17))

    def apse(self):
        rng = Random(18)
        for j in range(35):
            for k in range(-6, 7):
                x = (k + 0.5 * (j % 2)) * 1.15
                self.panel(
                    x,
                    j * 0.44,
                    x + 1.11,
                    j * 0.44 + 0.39,
                    24.2,
                    rng.choice(("#221537", "#29193e", "#211637", "#301b44")),
                )
        for side in SIDES:
            for j in (1, 2):
                self.window(
                    side * (3.13 + j * 0.82), 2.1, 7.8 - j, 0.32, 24.1, "#c982f9"
                )
            for j in (1, 2, 3):
                self.window(
                    side * (0.98 + j * 0.72), 1.8, 2.45 + 0.28 * j, 0.26, 24.1, PINK
                )
            for j in range(4):
                self.panel(
                    side * (3.46 + j * 0.055),
                    1,
                    side * (3.51 + j * 0.055),
                    11.8,
                    24,
                    ("#1c1033", "#582049", "#763465", "#1a1032")[j],
                )
        self.rose()
        # A small open door breaks the bright window into a backlit passage.
        for w, c in (
            (1.55, "#0d0b25"),
            (1.47, "#d99779"),
            (1.42, "#391941"),
            (1.29, "#120e2a"),
            (1.21, "#994576"),
            (1.09, "#120a29"),
            (0.85, "#db5680"),
            (0.79, "#ff986f"),
            (0.5, "#ffdd9a"),
        ):
            self.face(
                [
                    (a * w, 4.8 - (1.55 - w) * 0.72 - b * w, 23.8)
                    for a, b in (
                        (-1, 1.49),
                        (-0.88, 0.96),
                        (-0.52, 0.44),
                        (0, 0),
                        (0.52, 0.44),
                        (0.88, 0.96),
                        (1, 1.49),
                    )
                ]
                + [(w, 1.0, 23.8), (-w, 1.0, 23.8)],
                c,
            )
        for side in SIDES:
            self.face(
                [
                    (side * x, y, 23.7)
                    for x, y in (
                        (0.23, 1.21),
                        (0.23, 3.94),
                        (0.54, 3.55),
                        (0.78, 3.12),
                        (0.86, 1.21),
                    )
                ],
                "#431533",
            )
            self.line(
                [(side * 0.23, 1.21, 23.65), (side * 0.23, 3.88, 23.65)], "#ffe09e"
            )
        for step in range(10):
            z = 22.6 - step * 0.48
            y = 1.4 - step * 0.14
            half = 3.4 + step * 0.14
            self.panel(-half, y - 0.17, half, y, z, "#21112e")
            self.panel(-1.2, y - 0.17, 1.2, y, z, "#5c173f")
            self.line([(-half, y, z), (half, y, z)], "#b25a8c")
            self.line([(-1.2, y, z), (1.2, y, z)], "#bd6b82")
            for s in SIDES:
                if step % 2 == 0:
                    self.candles(s * 1.72, y, z, step + s)
        self.glow(0, 2.5, 23, 6, (66, 18, 12))

    def rib(self, z):
        """Carved arch, impost and fluted stone piers on both sides."""
        for s in SIDES:
            base = 5.5
            for i, (offset, color) in enumerate(
                [
                    (0.0, "#08081c"),
                    (0.14, "#191932"),
                    (0.21, "#363163"),
                    (0.28, "#180e29"),
                    (0.45, "#342662"),
                    (0.53, "#180e2b"),
                    (0.6, "#524a8d"),
                    (0.65, "#b487d6"),
                    (0.7, "#321b44"),
                ]
            ):
                # Two offset circles meet at the pointed apex.
                def arc(d, s=s, base=base):
                    radius = 6.7 - d
                    a = acos(2.2 / radius)
                    return [
                        (
                            s * (radius * cos(q * a / 32) - 2.2),
                            base + radius * sin(q * a / 32),
                            z,
                        )
                        for q in range(33)
                    ]

                outside = arc(offset)
                inside = arc(offset + 0.24 if i != 8 else offset + 0.09)
                self.face(outside + inside[::-1], color)
                self.panel(
                    s * (4.5 - offset), 0, s * (4.5 - offset - 0.21), base, z, color
                )
            for y, w, h, color in (
                (4.93, 0.52, 0.16, "#090925"),
                (5.04, 0.56, 0.09, "#833760"),
                (5.13, 0.63, 0.27, "#321c40"),
                (5.33, 0.76, 0.16, "#0d0b21"),
                (5.47, 0.77, 0.07, "#925379"),
                (5.55, 0.69, 0.08, "#231331"),
            ):
                self.panel(s * (4.1 - w), y, s * (4.1 + w), y + h, z, color)
            self.face(
                [
                    (s * 4.1, 4.81, z),
                    (s * 3.92, 5.21, z),
                    (s * 4.1, 5.55, z),
                    (s * 4.28, 5.21, z),
                ],
                DARK,
            )
            self.face(
                [
                    (s * 4.1, 4.94, z),
                    (s * 4.01, 5.21, z),
                    (s * 4.1, 5.44, z),
                    (s * 4.19, 5.21, z),
                ],
                PINK,
            )
            self.glow(s * 4.1, 5.21, z, 0.64, (55, 5, 22))
            # Keystones at the meeting point of the ribs.
            self.face(
                [
                    (0, 11.92, z),
                    (s * 0.34, 11.41, z),
                    (s * 0.19, 11.04, z),
                    (0, 10.78, z),
                ],
                "#130d28",
            )
            self.face([(0, 11.8, z), (s * 0.21, 11.39, z), (0, 10.92, z)], "#9f608b")
            self.face([(0, 11.64, z), (s * 0.095, 11.39, z), (0, 11.08, z)], CYAN)
            self.glow(0, 11.39, z, 0.75, (2, 17, 36))
            for j in range(1, 10):
                angle = 1.2 * j / 10
                self.line(
                    [
                        (
                            s * ((6.7 - k) * cos(angle) - 2.2),
                            base + (6.7 - k) * sin(angle),
                            z,
                        )
                        for k in (0.04, 0.64)
                    ],
                    "#180d2e",
                )

    def gallery(self, z):
        for s in SIDES:

            def wall(x, a, b, y, h, color, s=s):
                self.face(
                    [
                        (s * x, y, z + a),
                        (s * x, h, z + a),
                        (s * x, h, z + b),
                        (s * x, y, z + b),
                    ],
                    color,
                )

            wall(4.8, 0, 4, 0, 15, "#10102e")
            for j in range(3):
                at = 0.95 + 1.05 * j
                for w, col in (
                    (0.48, "#523267"),
                    (0.414, "#080922"),
                    (0.31, "#5270cd"),
                    (0.24, "#513885"),
                ):
                    self.face(
                        [
                            (s * 4.76, y, z + at + a * w)
                            for a, y in (
                                (-1, 4.2),
                                (-1, 7.75),
                                (0, 8.5 + w),
                                (1, 7.75),
                                (1, 4.2),
                            )
                        ],
                        col,
                    )
                for i in (-0.13, 0.13):
                    wall(4.75, at + i - 0.05, at + i + 0.05, 4.22, 7.78, "#69b8ed")
                for h in range(9):
                    wall(
                        4.74,
                        at - 0.34,
                        at + 0.34,
                        4.1 + h * 0.41,
                        4.16 + h * 0.41,
                        "#251a45",
                    )
            for h, color in ((4.14, "#89508b"), (4.22, "#100c26"), (4.31, "#513264")):
                wall(4.42, 0, 4, h, h + 0.08, color)
            # The ribbed vault rises from the two springing points each bay.
            crown = [
                (s * (4.50 - 6.64 * (1 - cos(t))), 5.50 + 6.64 * sin(t), z + 1.8 * t)
                for t in np.arange(0, 1.245, 0.02)
            ]
            self.face(crown + [(0, 12.8, z + 1.9), (s * 4.6, 12.4, z)], "#15122b")
            # Diagonal webs between the main arch bands.
            for start, end in ((z, z + 4), (z + 4, z)):
                self.line(
                    [
                        (
                            s * (4.52 * cos(t) - 1.1 * t),
                            5.56 + 5.63 * sin(t),
                            start + (end - start) * t / 1.32,
                        )
                        for t in np.arange(0, 1.33, 0.05)
                    ],
                    "#2c2149",
                    max(1, round(0.065 * self.f / (z + 1 - self.forward))),
                )

    def candles(self, x, y, z, seed):
        rng = Random(seed)
        for j in range(4):
            xc = x + rng.uniform(-0.17, 0.17)
            top = y + rng.uniform(0.13, 0.48)
            dh = 0.13 + 0.04 * sin(self.t * (9 + j) + seed)
            self.panel(xc - 0.033, y, xc + 0.033, top, z, "#ff8971")
            self.line([(xc, top, z), (xc + 0.013, top + dh, z)], "#fff2be")
            self.glow(xc, top, z, 0.29, (25, 9, 3))
        self.glow(x, y + 0.33, z, 0.93, (44, 9, 3))

    def lamp(self, s, z):
        x = s * 3
        y = 4.62
        self.line([(x, 8.5, z), (x, y, z)], "#08071b", 2)
        for n in range(18):
            self.panel(
                x - 0.035,
                y + 0.55 + n * 0.19,
                x + 0.035,
                y + 0.61 + n * 0.19,
                z,
                "#925563",
            )
        for w, color in (
            (0.21, DARK),
            (0.16, "#f8576f"),
            (0.107, "#ffa764"),
            (0.061, "#ffedac"),
        ):
            self.face(
                [
                    (x + a * w, y + b * w, z)
                    for a, b in (
                        (0, -2.65),
                        (-1, -1),
                        (-1, 1),
                        (0, 2.65),
                        (1, 1),
                        (1, -1),
                    )
                ],
                color,
            )
        for b in (-0.23, 0.23):
            self.panel(x - 0.24, y + b - 0.02, x + 0.24, y + b + 0.014, z, "#40152d")
        for j in (-1, 1):
            self.line(
                [
                    (x, y + 0.5, z),
                    (x + j * 0.32, y + 0.16, z),
                    (x + j * 0.32, y - 0.13, z),
                    (x, y - 0.51, z),
                ],
                "#ab6b71",
                1,
            )
            self.panel(x + j * 0.33, y - 0.14, x + j * 0.36, y + 0.18, z, "#422032")
            self.panel(x + j * 0.29, y - 0.15, x + j * 0.33, y - 0.09, z, "#e2917e")
        self.glow(x, y, z, 1.04, (109, 40, 8))

    def rack(self, s, z):
        """Each bay turns slightly towards the aisle, with a deep end panel."""
        if z + 1.43 - self.forward < self.f * 2.9 / self.cx:
            return
        rng = Random(5012 + int(z * 10) + s)

        def point(u, h):
            return s * (3.31 - 0.33 * u), h, z + 1.37 * u

        def strip(start, end, y, top, color):
            self.face(
                [point(start, y), point(end, y), point(end, top), point(start, top)],
                color,
            )

        top = 3.82
        self.panel(s * 3.31, 0.02, s * 4.4, top, z, "#120e2c")
        self.panel(s * 3.43, 0.18, s * 4.32, top - 0.15, z, "#0c0b20")
        for k in range(6):
            self.panel(
                s * 3.49, 2.62 + 0.07 * k, s * 4.08, 2.64 + 0.07 * k, z, "#352550"
            )
        for k in range(4):
            self.panel(
                s * 3.51, 0.33 + 0.17 * k, s * 3.55, 0.42 + 0.17 * k, z, "#482541"
            )
        for x in (3.34, 3.4, 4.34):
            self.panel(s * x, 0.12, s * (x + 0.013), top - 0.13, z, "#392452")
        for n in range(20):
            y = 0.45 + 0.062 * n
            self.panel(s * 3.64, y, s * 4.08, y + 0.017, z, "#25173f")
        strip(0, 1, 0.04, top, "#35224e")
        strip(0.016, 0.974, 0.08, top - 0.045, "#080822")
        strip(0.042, 0.948, 0.39, top - 0.28, "#08071a")
        for u in (0.027, 0.955):
            strip(u, u + 0.01, 0.16, top - 0.16, "#60457d")
            strip(u + 0.013, u + 0.025, 0.16, top - 0.16, "#291d43")
        strip(0.03, 0.97, 3.72, 3.743, "#a35891")
        strip(0.08, 0.92, 3.59, 3.623, "#71306e")
        strip(0.23, 0.77, 3.595, 3.622, PINK if int(z * 3) % 3 else "#8baddd")
        strip(0.31, 0.69, 0.176, 0.19, "#c75a9a")
        for j in range(17):
            h = 3.348 - j * 0.189
            strip(0.07, 0.93, h, h + 0.158, "#21183b" if j % 2 else "#2b2045")
            strip(0.074, 0.924, h + 0.147, h + 0.155, "#493360")
            strip(0.137, 0.79, h + 0.02, h + 0.125, "#0b0920")
            for k in range(5):
                col = 0.153 + 0.124 * k
                strip(col, col + 0.104, h + 0.047, h + 0.116, "#271f43")
                strip(col + 0.015, col + 0.085, h + 0.055, h + 0.094, "#11112d")
                if rng.random() < 0.4:
                    strip(col, col + 0.046, h + 0.033, h + 0.05, "#b44f9f")
            for k in range(2):
                u = 0.823 + k * 0.057
                phase = self.t * (2 + k) + rng.random() * tau
                on = sin(phase) > -0.28
                tint = (CYAN if k else PINK) if on else "#382755"
                strip(u, u + 0.034, h + 0.053, h + 0.088, tint)
            if j % 5 == 0:
                strip(
                    0.179,
                    0.685,
                    h + 0.042,
                    h + 0.067,
                    ("#7f57bd", "#913668", "#5bbedc")[(j // 5 + int(3 * z)) % 3],
                )
                if on:
                    self.glow(*point(0.6, h + 0.05), 0.24, (23, 4, 25))
        self.glow(*point(0.5, 3.61), 0.55, (37, 3, 26))
        # Bundled leads across the back of the cabinet.
        for k in range(4):
            self.line(
                [
                    (
                        s * (3.47 + 0.08 * k + 0.066 * sin(q * 0.68 + k)),
                        3.76 + 0.33 * sin(q * 0.31),
                        z + 0.112 * q,
                    )
                    for q in range(11)
                ],
                ("#0b0c24", "#27224d", "#100e25", "#2e2649")[k],
                3,
            )
        self.line([(s * 3.37, 3.82, z), (s * 3.04, 3.82, z + 1.37)], "#533c78")

    def floor(self, light):
        """Broken reflections of the arched windows and LEDs on dark stone."""
        horizon = self.cy
        yy, xx = np.mgrid[horizon + 1 : self.h, : self.w]
        xi = abs(xx - self.cx)
        z = self.f * self.eye / (yy - horizon)
        x = xi * z / self.f
        marble = np.array(self.im, dtype=np.float32)
        walls = np.maximum(self.f / (18 - self.forward), xi / 3.08)
        edge = horizon + self.eye * walls
        floor = yy >= edge
        rng = np.random.default_rng(824)
        rng_y = rng.standard_normal((self.h - horizon - 1, 1))
        dx = (rng_y * 2.3 + rng.standard_normal(x.shape) * 0.6).round().astype(int)
        dy = (rng_y * 3 + rng.standard_normal(x.shape) * 2).round().astype(int)
        source_y = (2 * edge - yy + dy).round().astype(int).clip(0, self.h - 1)
        source_x = (xx + dx).clip(0, self.w - 1)
        tile = (z + self.forward) % 1.11
        seam = (x % 1.24 < 0.023) | (tile < 0.036)
        reflect = 0.34 + 0.05 * rng_y + 0.038 * rng.standard_normal(x.shape)
        base = marble[source_y, source_x] + light[source_y, source_x] * 1.3
        base *= np.clip(reflect, 0.06, 0.7)[:, :, None]
        base += np.array([11, 9, 32])
        base += np.exp(-((0.7 * x) ** 2))[:, :, None] * [20, 2, 14]
        base[seam] *= 0.56
        base[tile > 1.094] += [18, 7, 14]
        base[(abs(x - 1.37) < 0.025) | (abs(x - 1.74) < 0.023)] += [98, 65, 40]
        base[abs(x - 1.56) + abs(tile - 0.55) * 0.32 < 0.12] += [88, 55, 39]
        base[
            (x + abs(tile - 0.555) * 0.92 < 0.51)
            & (x + abs(tile - 0.555) * 0.92 > 0.47)
        ] += [67, 35, 32]
        marble[horizon + 1 :][floor] = base[floor]
        return marble

    def compose(self):
        self.apse()
        for z in range(20, 3, -4):
            self.gallery(z)
            self.rib(z)
        for z in range(19, 4, -4):
            for s in SIDES:
                self.lamp(s, z)
        for j in range(10, -1, -1):
            for s in SIDES:
                self.rack(s, 3.7 + j * 1.39)

        light = np.zeros((self.h, self.w, 3), np.float32)
        for x, y, r, c in self.lights:
            left, right = max(0, x - r), min(self.w, x + r)
            top, bottom = max(0, y - r), min(self.h, y + r)
            if left >= right or top >= bottom:
                continue
            dy, dx = np.ogrid[top - y : bottom - y, left - x : right - x]
            glow = np.maximum(0, 1 - np.sqrt(dx * dx + dy * dy) / r) ** 2
            light[top:bottom, left:right] += glow[:, :, None] * c
        im = self.floor(light) + light
        y, x = np.ogrid[: self.h, : self.w]
        shadow = ((x - self.cx) / self.cx) ** 2 + ((y - self.h / 2) / (self.h / 2)) ** 2
        mist = np.exp(
            -(((x - self.cx) / (self.cx * 0.39)) ** 2) - ((y - self.cy) / 71) ** 2
        )
        im += mist[:, :, None] * [24, 3, 16]
        # Daylight filtered through the tall blue windows.
        for side in SIDES:
            q = (x - self.cx) * side
            ray = (q + y * 0.45) / self.f
            shafts = np.exp(-(((ray - 0.856) / 0.081) ** 2)) + 0.51 * np.exp(
                -(((ray - 0.967) / 0.022) ** 2)
            )
            shafts *= np.clip(1.4 - y / self.cy, 0, 1)
            im += shafts[:, :, None] * [5, 21, 49]
        im *= np.clip(1.01 - 0.247 * shadow, 0.50, 1)[:, :, None]
        # Bleed the brightest glass and the rack indicators into the air.
        bright = Image.fromarray(np.clip((im - 86) * 1.36, 0, 255).astype(np.uint8))
        im += np.asarray(bright.filter(ImageFilter.BoxBlur(2))) * 0.30
        im += np.asarray(bright.filter(ImageFilter.BoxBlur(10))) * 0.34
        result = Image.fromarray(
            np.clip(im - (np.maximum(0, im - 205) * 0.73), 0, 255).astype(np.uint8)
        )
        draw = ImageDraw.Draw(result)
        rng = Random(62)
        for _ in range(880):
            z = rng.uniform(4, 22)
            xp = rng.uniform(-3.3, 3.3)
            yp = rng.uniform(0.19, 10.3)
            phase = self.t + rng.random() * tau
            u, v = self.xy(xp + 0.13 * cos(phase), yp + 0.22 * sin(phase), z)
            if cos(phase * 2) > 0.3:
                draw.point((u, v), GOLD if cos(phase * 2) > 0.96 else "#af8396")
        return result


def make_frame(args):
    return Hall(*args).compose()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--stills", action="store_true")
    parser.add_argument("--output", type=Path, default=BASE / "backgrounds")
    args = parser.parse_args()
    # Spawn workers without inheriting the open FFmpeg input pipe.
    with ProcessPoolExecutor(6, mp_context=get_context("spawn")) as pool:
        for portrait in (False, True):
            target = args.output / "portraits" if portrait else args.output
            target.mkdir(parents=True, exist_ok=True)
            size = ZOOM[::-1] if portrait else ZOOM
            poster = make_frame((0, portrait))
            poster.resize(size, PIXEL).save(target / f"{NAME}.png")
            if not args.stills:
                (target / "loops").mkdir(exist_ok=True)
                with encode(
                    target / "loops" / f"{NAME}.mp4",
                    portrait,
                    crf=21,
                    raw_size=poster.size,
                ) as pipe:
                    for frame in pool.map(
                        make_frame, ((i, portrait) for i in range(FRAMES))
                    ):
                        pipe.stdin.write(frame.tobytes())
                if pipe.returncode:
                    raise RuntimeError("Encoding failed")

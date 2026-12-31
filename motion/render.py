# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=2", "Pillow>=11"]
# ///
"""Animate the layers of Vampiric Web's castle poster. See README.md."""

import subprocess
from argparse import ArgumentParser
from math import cos, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageOps

BASE = Path(__file__).resolve().parent.parent
ART = BASE / "artwork"
FPS = 24
FRAMES = 12 * FPS
NAMES = ["1-twilight", "2-midnight"]
W, H, HEAD = 640, 384, 64
PIXEL = Image.Resampling.NEAREST
ZOOM = (3840, 2160)


def layer(i):
    return Image.open(next(ART.glob(f"{i:02}.*.png"))).convert("RGBA")


def grade(layer, tones):
    """Palette-map each material independently and retain its original alpha."""
    rgb = np.array(layer)
    y = rgb[:, :, :3] @ np.array([0.29, 0.58, 0.13])
    x, stops = zip(*tones)
    for i, values in enumerate(zip(*(bytes.fromhex(v) for v in stops))):
        rgb[:, :, i] = np.interp(y, x, values)
    return Image.fromarray(rgb)


def paste(dest, overlay, x=0, y=0):
    dest.paste(overlay, (x, y), overlay)


def canvas():
    return Image.new("RGBA", (W, H))


def expanded(layer):
    """Extend the far ridges behind the right-hand pine grove."""
    panel = canvas()
    paste(panel, layer, 0, HEAD)
    paste(panel, ImageOps.mirror(layer.crop((0, 0, 120, 320))), 520, HEAD)
    return panel


def starfield(midnight):
    # Use the original star field to continue the layered sky over the pennant.
    sky = expanded(layer(0)).convert("RGB")
    a = np.array(sky)
    early = a[HEAD : HEAD * 2].astype(float)
    stars = early - np.median(early, axis=1)[:, None, :]
    a[:HEAD] = np.clip(
        np.roll(stars, 314, axis=1)
        + np.linspace([17, 16, 38], [36, 29, 67], 22).repeat(3, axis=0)[
            -HEAD:, None, :
        ],
        0,
        255,
    )
    twinkles = [
        (x, y + HEAD)
        for x, y in [
            (104, 69),
            (166, 32),
            (246, 48),
            (285, 12),
            (399, 22),
            (459, 65),
            (496, 40),
        ]
    ]
    if midnight:
        a = np.asarray(
            grade(
                Image.fromarray(a),
                [
                    (16, "121125"),
                    (34, "1d1e42"),
                    (64, "303068"),
                    (107, "4e5ba1"),
                    (153, "736dd1"),
                    (185, "bd93f9"),
                    (225, "8be9fd"),
                    (244, "f8f8f2"),
                ],
            )
        )
    return Image.fromarray(a), twinkles


def set_up(midnight):
    field, glints = starfield(midnight)
    moon = layer(1)
    clouds = expanded(layer(2))
    hills = expanded(layer(3))
    keep = layer(4)
    island = expanded(layer(5))
    waves = expanded(layer(6)).crop((0, HEAD + 250, W, H))
    foreground = expanded(layer(7))
    # The windbreak on the east shore uses a larger scale for depth.
    crop = ImageOps.mirror(layer(7).crop((0, 68, 198, 320)))
    paste(foreground, layer(7).crop((1, 0, 137, 320)), 494, HEAD)
    paste(foreground, crop.resize((212, 304), PIXEL), 428, H - 304)
    if midnight:
        moon = grade(
            moon,
            [
                (16, "121125"),
                (34, "1d1e42"),
                (64, "303068"),
                (107, "4e5ba1"),
                (153, "757ede"),
                (184, "8be9fd"),
                (240, "d8fbff"),
                (255, "f8f8f2"),
            ],
        )
        clouds = grade(
            clouds, [(50, "252554"), (84, "39356b"), (145, "6266ae"), (230, "bfd7ff")]
        )
        hills = grade(
            hills, [(60, "212145"), (98, "373872"), (119, "5058a0"), (165, "9487d8")]
        )
        # Keep the firelight warm against blue stone.
        stone = [
            (24, "121127"),
            (38, "1b1c39"),
            (65, "303458"),
            (101, "525593"),
            (143, "9c8ed7"),
            (190, "bfc8ff"),
            (240, "fff0de"),
        ]

        def chilled(frame):
            normal = np.array(frame)
            cool = np.array(grade(frame, stone))
            fire = (normal[:, :, 0] > 190) & (normal[:, :, 1] < 250)
            cool[fire] = normal[fire]
            return Image.fromarray(cool)

        keep = chilled(keep)
        island = chilled(island)
        foreground = grade(foreground, [(16, "101128"), (41, "24254c"), (68, "3a4375")])
        waves = chilled(waves)
    paste(field, moon, -119 if midnight else 0, HEAD)
    pennant = keep.crop((302, 13, 334, 24))
    keep.paste((0, 0, 0, 0), (302, 13, 334, 24))
    paste(hills, keep, 0, HEAD)
    paste(hills, island)
    # Transparent groups above and below a jet stream move at different rates.
    bounds = [
        (0, 0, 258, HEAD + 76),
        (258, 0, W, HEAD + 76),
        (0, HEAD + 76, 338, H),
        (338, HEAD + 76, W, H),
    ]
    fragments = [(clouds.crop(b), b[0], b[1]) for b in bounds]
    return field, glints, fragments, hills, pennant, np.asarray(waves), foreground


def flag(out, sprite, angle):
    # The hoist is anchored. Waves travel towards the fork at the fly.
    for i in range(sprite.width):
        s = (sprite.width - i) / sprite.width
        dy = round(s * (2.2 * sin(7 * angle - 6 * s) + 0.8 * sin(11 * angle - 8 * s)))
        paste(out, sprite.crop((i, 0, i + 1, sprite.height)), 302 + i, HEAD + 13 + dy)


def bat(out, x, y, sprite, beat, direction):
    # Split the silhouette at its shoulders. Animate each wing in sections,
    # with a slight delay from wrist to tip and a glide between strokes.
    half = sprite.width // 2
    for i in range(sprite.width):
        p = (i - half) / half
        spread = abs(p)
        dy = round(
            (0.48 * sin(beat - spread * 0.78) + 0.15) * half * spread
            + direction * p * half * 0.10
        )
        paste(
            out,
            sprite.crop((i, 0, i + 1, sprite.height)),
            x + i - half,
            y - sprite.height // 2 + dy + HEAD,
        )


def shimmer(waves, theta):
    # Interference between two small wave trains disturbs the reflections.
    h, w = waves.shape[:2]
    y, x = np.ogrid[:h, :w]
    swell = np.sin(0.096 * x + y * 1.17 + theta * 4)
    cross = np.cos(0.058 * x - y * 0.51 - theta * 3)
    sx = np.rint((0.45 + y / 45) * (swell + cross * 0.61)).astype(int)
    rows = waves[y, np.clip(x + sx, 0, w - 1)].astype(float)
    rows[:, :, :3] *= (1 + 0.13 * cross * swell)[:, :, None]
    return Image.fromarray(np.clip(rows, 0, 255).astype(np.uint8))


def glow(out, lights, angle):
    for i, (x, y, r) in enumerate(lights):
        y += HEAD
        box = (x - r, y - r, x + r + 1, y + r + 1)
        light = np.array(out.crop(box)).astype(float)
        b, a = np.ogrid[-r : r + 1, -r : r + 1]
        lum = sin(3 * angle + i * 1.8) + 0.38 * cos(10 * angle + 1.32 * i)
        amount = np.maximum(0, 1 - (a * a + b * b) / r**2) ** 2 * lum
        light += amount[:, :, None] * [16, 6, 7]
        out.paste(Image.fromarray(light.clip(0, 255).astype("uint8")), box)


def animate(midnight=False):
    field, glints, clouds, valley, pennant, waves, near = set_up(midnight)
    lights = [
        (333, 126, 16),
        (334, 92, 11),
        (296, 132, 11),
        (364, 135, 10),
        (296, 171, 10),
        (257, 177, 7),
        (221, 180, 8),
        (185, 183, 8),
        (149, 186, 7),
    ]
    bats = layer(8)
    little = bats.crop((224, 99, 239, 106))
    large = bats.crop((240, 79, 269, 91))
    flight = [
        (216, 99, 26, 8, little, 20),
        (240, 70, 23, 9, large, 16),
        (267, 41, 24, 7, little, 18),
        (421, 66, 25, 7, little, 21),
        (453, 38, 37, 10, large, 15),
    ]
    rng = Random(73)
    # Points have a full-period path or wrap beyond a viewport edge.
    flecks = [
        (
            rng.randrange(W),
            rng.randrange(H),
            rng.random() * tau,
            rng.choice([1, 1, 1, 1, 2]),
        )
        for _ in range(235 if midnight else 41)
    ]

    def frame_at(frame):
        angle = tau * (frame % FRAMES) / FRAMES
        out = field.copy()
        for i, (x, y) in enumerate(glints):
            if midnight and x in [166, 246]:
                continue
            box = x - 2, y - 3, x + 3, y + 4
            spot = out.crop(box)
            dim = Image.new("RGB", spot.size, out.getpixel((x - 3, y - 3)))
            out.paste(
                Image.blend(spot, dim, 0.32 + 0.3 * cos(angle * (2 + i % 3) - i * 4.7)),
                box,
            )
        for j, (cloud, x, y) in enumerate(clouds):
            shift = round((6 + j % 2 * 3) * sin(angle + j * 0.63))
            paste(out, cloud, x + shift, y)
            if shift > 0 and x == 0:
                paste(out, cloud.crop((0, 0, shift, cloud.height)), 0, y)
            if shift < 0 and x > 0:
                paste(
                    out,
                    cloud.crop((cloud.width + shift, 0, cloud.width, cloud.height)),
                    W + shift,
                    y,
                )
        if not midnight:
            for j, (x, y, w, h, sprite, pace) in enumerate(flight):
                phi = angle + 1.3 * j
                bat(
                    out,
                    round(x + w * sin(phi)),
                    round(y + h * cos(2 * phi) + 2 * sin(3 * phi)),
                    sprite,
                    angle * pace + j,
                    cos(phi),
                )
        paste(out, valley)
        flag(out, pennant, angle)
        glow(out, lights, angle)
        paste(out, shimmer(waves, angle), 0, HEAD + 250)
        paste(out, near)
        pix = out.load()
        for x, y, p, n in flecks:
            if midnight:
                # Depth determines fall speed. Wind is a bounded eddy.
                dx = round(x + 14 * sin(angle * n + p) + 6 * sin(2 * angle + p / 2)) % W
                dy = round(y + (H + 4) * angle / tau * n) % (H + 4) - 2
                c = (203, 223, 255)
                alpha = 0.27 + 0.14 * sin(3 * angle + p) + 0.12 * (n - 1)
            else:
                # Fireflies follow small orbits above the forest floor.
                dx = round(x + 8 * sin(angle + p) + 2 * sin(3 * angle - p)) % W
                dy = HEAD + 192 + y % 112 + round(7 * cos(2 * angle + p))
                c = (255, 168, 175)
                alpha = max(0, 0.5 + 0.5 * sin(n * 2 * angle + p)) ** 3 * 0.88
            for k in range(n):
                if 0 <= dy + k < H:
                    orig = pix[dx, dy + k]
                    pix[dx, dy + k] = tuple(
                        round(a + (b - a) * alpha) for a, b in zip(orig, c)
                    )
        return out

    return frame_at


def view(scene, midnight, portrait):
    if portrait:
        x = 191 if midnight else 219
        window = (x, 0, x + 216, H)
    elif midnight:
        window = (40, HEAD - 21, 520, HEAD + 249)
    else:
        window = (0, 24, 640, H)
    crop = scene.crop(window)
    w, h = crop.size
    y, x = np.ogrid[-1 : 1 : h * 1j, -1 : 1 : w * 1j]
    shade = np.maximum(0, 0.46 * (x**2 + 0.52 * y**2 - 0.54))
    tint = np.array([14, 13, 32])
    a = np.asarray(crop)
    return Image.fromarray(np.rint(a + (tint - a) * shade[:, :, None]).astype(np.uint8))


def encode(path, portrait, crf=16, raw_size=None):
    size = ZOOM[::-1] if portrait else ZOOM
    # Binary PPM headers can also occur in the pixel data of complex scenes.
    # Accept fixed-size frames so these scenes can bypass the PPM parser.
    source = ["-f", "image2pipe", "-c:v", "ppm"]
    if raw_size is not None:
        source = ["-f", "rawvideo", "-pixel_format", "rgb24",
                  "-video_size", f"{raw_size[0]}x{raw_size[1]}"]
    return subprocess.Popen(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            *source,
            "-framerate",
            str(FPS),
            "-i",
            "pipe:0",
            "-an",
            "-vf",
            f"scale={size[0]}:{size[1]}:flags=neighbor:out_color_matrix=bt709,format=yuv420p",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-colorspace",
            "bt709",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-threads",
            "6",
            "-crf",
            str(crf),
            "-movflags",
            "+faststart",
            str(path),
        ],
        stdin=subprocess.PIPE,
    )


def render(index, destination, stills):
    name = NAMES[index]
    scene = animate(bool(index))
    pipes = {}
    for frame in range(1 if stills else FRAMES):
        raw = scene(frame)
        for portrait in (False, True):
            target = destination / "portraits" if portrait else destination
            small = view(raw, bool(index), portrait)
            size = ZOOM[::-1] if portrait else ZOOM
            if not frame:
                target.mkdir(parents=True, exist_ok=True)
                small.resize(size, PIXEL).save(target / f"{name}.png")
                if stills:
                    continue
                (target / "loops").mkdir(exist_ok=True)
                pipes[portrait] = encode(target / "loops" / f"{name}.mp4", portrait)
            if not stills:
                small.save(pipes[portrait].stdin, format="PPM")
    for pipe in pipes.values():
        pipe.stdin.close()
    results = [pipe.wait() for pipe in pipes.values()]
    if any(results):
        raise RuntimeError("Encoding failed")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--stills", action="store_true")
    parser.add_argument("--only", choices=NAMES)
    parser.add_argument("--output", type=Path, default=BASE / "backgrounds")
    opts = parser.parse_args()
    for i, name in enumerate(NAMES):
        if opts.only is None or opts.only == name:
            render(i, opts.output, opts.stills)

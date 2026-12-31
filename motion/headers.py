# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=2", "Pillow>=11"]
# ///
"""Render the four app scenes from their wide profile illustrations."""
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
# Left edge of the desktop and phone crops on the 2172 x 724 plate.
CROPS = {"12-flight": (814, 1450), "13-terminal": (690, 1135),
         "14-skyfall": (782, 1270), "15-sanctum": (837, 1277)}


def lights(name, image):
    r, g, b = image.astype(float).transpose(2, 0, 1)
    y, x = np.indices(r.shape)
    if name == "15-sanctum":
        # Cluster the rack LEDs by bay and pulse the glass separately.
        mask = (r > 165) & (g < 145) & (b > 47)
        rack = (y > 300) & (abs(x - 1480) > 160)
        return mask, np.where(rack, x // 26 + y // 12, 0), np.where(rack, 7, 2), .38
    if name == "13-terminal":
        cursor = (x > 1340) & (x < 1405) & (y > 302) & (y < 330) & (g > 100)
        candles = (r > 185) & (b > 185) & (x < 1070) & (y < 410)
        screen = (x > 1250) & (x < 1520) & (y > 180) & (y < 414) & (b > 32)
        return cursor | candles | screen, np.where(cursor, 0, np.where(screen, y / 24, x // 46)), np.where(cursor, 12, 19), np.where(cursor, .9, .28)
    if name == "14-skyfall":
        # Highlights travel down the falls and disperse into spray.
        falls = (y > 332) & (y < 640) & (x > 945) & (x < 1680)
        return falls & (g > 168) & (b > 219), x // 4 - y / 11, 9, .32
    lamps = (r > 198) & (y > 360) & (g < 160)
    water = (y > 646) & (b > 155)
    moon = ((x - 1647)**2 + (y - 248)**2 < 209**2) & (r > 170)
    return lamps | water | moon, np.where(water, y + x / 43, 0), np.where(water, 5, 2), np.where(moon, .16, .38)


def render(name):
    left, phone = CROPS[name]
    plate = np.array(Image.open(ROOT / "motion/headers" / (name + ".png")).convert("RGB"))
    mask, phase, speed, depth = lights(name, plate)
    phase, speed, depth = [np.broadcast_to(a, mask.shape)[mask] for a in (phase, speed, depth)]
    original = plate[mask].astype(float)
    opening = plate.copy()
    opening[mask] = original * (1 - depth[:, None] * (.5 - .5 * np.cos(phase[:, None])))
    pixels = plate.copy()
    outputs = []
    for folder, start, width, size in [("", left, 1280, (3840, 2160)), ("portraits", phone, 405, (2160, 3840))]:
        path = ROOT / "backgrounds" / folder
        scale = f"crop={width}:720:{start}:0,scale={size[0]}:{size[1]}:flags=bicubic:out_color_matrix=bt709,format=yuv420p,setsar=1"
        outputs.extend(["-map", "0:v", "-vf", scale, "-c:v", "libx264", "-threads", "4",
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-preset", "veryfast", "-crf", "17", "-movflags", "+faststart",
                        str(path / "loops" / (name + ".mp4"))])
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                        "-s", "2172x724", "-i", "-", "-vf", scale.split(":out_color_matrix")[0],
                        "-frames:v", "1", str(path / (name + ".png"))], input=opening.tobytes(), check=True)
    args = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", "2172x724", "-r", "24", "-i", "-", *outputs]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for i in range(288):
            dim = depth * (.5 - .5 * np.cos(phase + speed * (2 * np.pi * i / 288)))
            pixels[mask] = original * (1 - dim[:, None])
            encoder.stdin.write(pixels.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError(name)


if __name__ == "__main__":
    for scene in sys.argv[1:] or CROPS:
        render(scene)

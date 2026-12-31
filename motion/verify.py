# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=2", "Pillow>=11"]
# ///
"""Check the posters, decode each loop and compare its seam to ordinary frame changes."""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageSequence

sys.dont_write_bytecode = True
from render import BASE, FPS, FRAMES, NAMES, PIXEL, ZOOM, animate, view
from vault import NAME as VAULT, Hall, beacon


def verify_mark(name):
    path = BASE / f"logo/marks/{name}-animated.webp"
    with Image.open(path) as clip:
        assert clip.size == (128, 128)
        assert clip.mode == "RGBA" and clip.info["loop"] == 0
        elapsed = 0
        frames = []
        for frame in ImageSequence.Iterator(clip):
            frames.append(frame.tobytes())
            elapsed += frame.info["duration"]
        assert elapsed == 4000, f"{name} should finish a cycle in four seconds"
        assert len(set(frames)) > 24, f"{name} is missing animation frames"
        if name == "vampiric-cli":
            assert frames[0] == frames[-1], "Vamp CLI should return to rest"
        rgba = np.frombuffer(b"".join(frames), "uint8").reshape(-1, 128, 128, 4)
        # Lossless WebP can retain arbitrary RGB under transparent pixels.
        # Compare visible colours at the seam, including the alpha channel.
        ends = np.stack([np.asarray(Image.fromarray(rgba[i]).convert("RGBa")) for i in (0, -1)])
        seam = np.abs(ends[0].astype(np.int16) - ends[1]).mean()
        assert seam < 1, f"{name} jumps at the loop point"
        if name in ("vampiric-cloud", "vampiriccloud-site"):
            # Follow the transparent opening inside each wing. A pulse of
            # the whole cloud should not pass for a wingbeat.
            for x in (30, 88):
                openings = rgba[:, 42:81, x:x + 10, 3] < 128
                heights = [np.where(wing)[0].mean() for wing in openings if wing.any()]
                assert np.ptp(heights) > 10, "Missing wingbeat in the Cloud cutout"
        if name == "hemocortex":
            # A WebP can pack several held frames into a single pose.
            assert len(beacon()) == FPS * 4
            towers = rgba[:, 74, (36, 92)]
            on = (towers[:, :, 1] > 215) & (towers[:, :, 3] > 215)
            assert not on[[0, -1]].any() and on.all(axis=1).any()
            assert on[:, 0].argmax() < on[:, 1].argmax(), "Expected left beacon first"
            tip = (rgba[:, 75:, 64, 3] > 128).argmax(axis=1)
            assert np.ptp(tip) > 15, "Missing blood drop movement"
        if name == "original-hemocortex-skim":
            assert len(frames) == 96, "Expected 24 Hemocortex frames per second"
            # The tilted ring reveals pairs of cyan lights from bottom to top.
            # Check that each layer stays lit, then clears for the next scan.
            red, green, blue, alpha = rgba[:, :, 42:55].transpose(3, 0, 1, 2)
            cyan = (red < 180) & (green > 210) & (blue > 230) & (alpha > 240)
            lit = np.stack(
                [cyan[:, y-1:y+2].sum(axis=(1, 2)) >= 10 for y in (91, 71, 47)], axis=1
            )
            assert not lit[[0, -1]].any() and lit[46:50].all(), "Missing database lights"
            # Ignore the brief glint when the scanning ring passes a layer.
            first = (lit[:-2] & lit[1:-1] & lit[2:]).argmax(axis=0)
            assert first[0] < first[1] < first[2], "Expected an upward scan"
        if name == "original-hemocortex-tidepool":
            assert len(frames) == 96, "Expected 24 Hemocortex frames per second"
            # The pink drop crosses the gap, then the middle layer lights up cyan.
            red, green, blue, alpha = rgba[:, 65, 64].T
            drop = (red > 235) & (green < 150) & (blue > 175) & (alpha > 240)
            flash = (rgba[:, 88, 34, 1] > 200) & (rgba[:, 88, 34, 3] > 240)
            assert drop.any() and flash.any() and drop.argmax() < flash.argmax(), (
                "Missing Hemocortex drop or impact"
            )
        if name == "vampiric-site":
            # Both brackets open outwards around the star.
            for edge in (0, -1):
                positions = [np.where(f[60, :, 3] > 128)[0][edge] for f in rgba]
                assert np.ptp(positions) >= 4, "Missing bracket movement"
        print(f"{path.name} · {len(frames)} frames · {elapsed} ms")


def verify(root, name, portrait, first=None):
    path = root / "loops" / f"{name}.mp4"
    info = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
        )
    )["streams"]
    assert len(info) == 1, "Expected a silent loop with one video stream"
    video = info[0]
    size = ZOOM[::-1] if portrait else ZOOM
    assert (video["width"], video["height"]) == size
    assert (video["codec_name"], video["pix_fmt"], video["color_space"]) == (
        "h264",
        "yuv420p",
        "bt709",
    )
    assert video["r_frame_rate"] == f"{FPS}/1"
    assert int(video["nb_frames"]) == FRAMES
    assert float(video["duration"]) == FRAMES / FPS
    poster = Image.open(root / f"{name}.png")
    assert poster.size == size and poster.mode == "RGB"
    if name == VAULT:
        hall = Hall(0, portrait)
        opening = hall.compose()
        assert opening.tobytes() == Hall(FRAMES, portrait).compose().tobytes()
        assert opening.resize(size, PIXEL).tobytes() == poster.tobytes()
        approach = Hall(FRAMES // 2, portrait)

        # A camera dolly gives nearby cabinets greater parallax than the rose window.
        def displacement(depth):
            return approach.xy(3, 3, depth)[0] - hall.xy(3, 3, depth)[0]

        assert displacement(9) > 3 * displacement(24) > 0
        expected = opening
    elif first is None:
        # Finished artwork. Compare the decoded video with its supplied still.
        expected = poster.resize((size[0] // 4, size[1] // 4), PIXEL)
    else:
        expected = view(first, name == "2-midnight", portrait)
        assert poster.tobytes() == expected.resize(size, PIXEL).tobytes(), (
            "Poster differs from frame zero"
        )
    # Read the centre of each art pixel after decoding at native resolution.
    w, h = expected.size
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-threads",
        "4",
        "-i",
        str(path),
        "-vf",
        f"scale={w}:{h}:flags=neighbor:in_color_matrix=bt709",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as decoder:
        previous = None
        diff = []
        for _ in range(FRAMES):
            frame = np.frombuffer(decoder.stdout.read(w * h * 3), "uint8").astype(
                np.int16
            )
            if previous is None:
                initial = frame
                poster_error = np.mean(np.abs(initial - np.asarray(expected).ravel()))
                assert poster_error < 6, "Encoded frame does not match the poster"
            else:
                diff.append(np.mean(np.abs(frame - previous)))
            previous = frame
        assert not decoder.stdout.read(1), "Extra frames"
    assert decoder.returncode == 0, "Video failed to decode"
    seam = np.mean(np.abs(initial - previous))
    assert np.mean(diff) > 0.01, "Static video"
    assert seam < 1.5 * max(diff), "Unexpected jump at the seam"
    print(
        f"{path.name} {size[0]} × {size[1]} · {FRAMES} frames · mean RGB delta at seam {seam:.3f} · peak {max(diff):.3f}"
    )


if __name__ == "__main__":
    location = Path(sys.argv[1]) if len(sys.argv) == 2 else BASE / "backgrounds"
    shipped = location.resolve() == BASE / "backgrounds"
    other = ("3-nightfall", "4-archive", "5-observatory", "6-tidepool",
             "7-night-shift", "8-stargazer", "9-moonrise", VAULT, "11-cathedral",
             "12-flight", "13-terminal", "14-skyfall", "15-sanctum")
    assert any((location / f"{name}.png").exists() for name in (*NAMES, *other)), (
        f"No recognised posters in {location}"
    )
    if shipped:
        for mark in ("vampiric-cli", "vampiric-cloud", "hemocortex", "original-hemocortex-tidepool", "original-hemocortex-skim",
                     "vampiric-site", "vampiriccloud-site", "hemocortex-site"):
            verify_mark(mark)
    for index, name in enumerate(NAMES):
        if not shipped and not (location / f"{name}.png").exists():
            continue
        frame_at = animate(bool(index))
        poster = frame_at(0)
        assert poster.tobytes() == frame_at(FRAMES).tobytes()
        verify(location, name, False, poster)
        verify(location / "portraits", name, True, poster)
    # Each renderer can also target a separate temporary directory.
    for name in other:
        if shipped or (location / f"{name}.png").exists():
            verify(location, name, False)
            verify(location / "portraits", name, True)

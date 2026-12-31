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


def verify_cli():
    path = BASE / "logo/marks/vampiric-cli-animated.webp"
    with Image.open(path) as clip:
        assert clip.mode == "RGBA" and clip.info["loop"] == 0
        elapsed = 0
        frames = []
        for frame in ImageSequence.Iterator(clip):
            frames.append(frame.tobytes())
            elapsed += frame.info["duration"]
        assert elapsed == 4000, "Vamp CLI should finish a cycle in four seconds"
        assert len(set(frames)) > 24, "Vamp CLI is missing animation frames"
        assert frames[0] == frames[-1], "Vamp CLI should return to rest"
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
    if first is None:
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
    if location.resolve() == BASE / "backgrounds":
        verify_cli()
    for index, name in enumerate(NAMES):
        frame_at = animate(bool(index))
        poster = frame_at(0)
        assert poster.tobytes() == frame_at(FRAMES).tobytes()
        verify(location, name, False, poster)
        verify(location / "portraits", name, True, poster)
    # Temporary outputs of render.py contain only the two layered scenes.
    for name in ("3-nightfall", "4-archive", "5-observatory", "6-tidepool",
                 "7-night-shift", "8-stargazer", "9-moonrise"):
        if location.resolve() == BASE / "backgrounds" or (location / f"{name}.png").exists():
            verify(location, name, False)
            verify(location / "portraits", name, True)

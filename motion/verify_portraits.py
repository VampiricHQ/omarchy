"""Check exported Grok Bot artwork with Pillow and rsvg-convert."""

import subprocess
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageSequence

from nocturne import names, pose


def verify(folder):
    for name in names:
        raw = subprocess.check_output(["rsvg-convert", str(folder / f"{name}.svg")])
        svg = Image.open(BytesIO(raw)).convert("RGBA")
        for directory, size in [(folder, 256), (folder / "1024", 1024)]:
            dimensions = (size, size)
            still = Image.open(directory / f"{name}.png").convert("RGBA")
            assert still.size == dimensions
            if size == 256:
                assert svg.tobytes() == still.tobytes(), name
            assert still.tobytes() == pose(name, 0).resize(dimensions, 0).tobytes()
            with Image.open(directory / f"{name}.gif") as gif:
                assert gif.info["loop"] == 0 and gif.size == dimensions
                tick = 0
                snapshots = set()
                for frame in ImageSequence.Iterator(gif):
                    dt = frame.info["duration"]
                    assert dt % 50 == 0 and dt > 0
                    rgba = frame.convert("RGBA")
                    data = rgba.resize((32, 32), 0)
                    assert rgba.tobytes() == data.resize(dimensions, 0).tobytes()
                    left, top, right, bottom = data.getbbox()
                    assert min(left, top) > 0 and max(right, bottom) < 32
                    snapshots.add(data.tobytes())
                    for _ in range(dt // 50):
                        assert data.tobytes() == pose(name, tick).tobytes(), (
                            name,
                            size,
                            tick,
                        )
                        tick += 1
                assert tick == 80 and len(snapshots) > 10, (name, size, tick)
                print(name, size, gif.n_frames, "frames", len(snapshots), "poses")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))

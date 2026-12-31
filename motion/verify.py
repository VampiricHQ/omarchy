# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2", "Pillow>=11"]
# ///
"""Compare the original Python artwork masters, then verify exports in Blood.

Run ./motion/verify directly when checking only the finished assets.
"""

import os
import sys
from pathlib import Path

from PIL import Image

sys.dont_write_bytecode = True
from render import BASE, FPS, FRAMES, NAMES, PIXEL, ZOOM, animate, view
from vault import NAME as VAULT, Hall, beacon


def check_still(root, name, portrait, frame):
    folder = root / "portraits" if portrait else root
    size = ZOOM[::-1] if portrait else ZOOM
    with Image.open(folder / f"{name}.png") as poster:
        assert poster.tobytes() == frame.resize(size, PIXEL).tobytes(), (
            f"{poster.filename} differs from the original frame zero"
        )


def check_masters(root):
    shipped = root == BASE / "backgrounds"
    if shipped:
        assert len(beacon()) == FPS * 4
    for index, name in enumerate(NAMES):
        if not shipped and not (root / f"{name}.png").exists():
            continue
        frame = animate(bool(index))
        opening = frame(0)
        assert opening.tobytes() == frame(FRAMES).tobytes()
        for portrait in (False, True):
            check_still(root, name, portrait, view(opening, bool(index), portrait))

    if shipped or (root / f"{VAULT}.png").exists():
        for portrait in (False, True):
            hall = Hall(0, portrait)
            opening = hall.compose()
            assert opening.tobytes() == Hall(FRAMES, portrait).compose().tobytes()
            check_still(root, VAULT, portrait, opening)
            approach = Hall(FRAMES // 2, portrait)

            # Cabinets move faster than the distant rose window during the dolly.
            def displacement(depth):
                return approach.xy(3, 3, depth)[0] - hall.xy(3, 3, depth)[0]

            assert displacement(9) > 3 * displacement(24) > 0


if __name__ == "__main__":
    if len(sys.argv) > 2:
        sys.exit("Usage: uv run motion/verify.py [backgrounds]")
    folder = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else BASE / "backgrounds"
    check_masters(folder)
    verifier = BASE / "motion/verify"
    os.execv(verifier, [str(verifier), str(folder)])

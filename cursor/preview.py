#!/usr/bin/env python3
"""Draw the native 72 px files in a gallery using Pycairo."""

import io
import sys
from pathlib import Path
from zipfile import ZipFile

import cairo

ROWS = [
    [
        "left_ptr",
        "right_ptr",
        "center_ptr",
        "pointer",
        "grab",
        "grabbing",
        "text",
        "vertical-text",
        "crosshair",
    ],
    [
        "wait",
        "progress",
        "copy",
        "alias",
        "help",
        "context-menu",
        "no-drop",
        "not-allowed",
        "X_cursor",
    ],
    [
        "n-resize",
        "ne-resize",
        "e-resize",
        "se-resize",
        "s-resize",
        "sw-resize",
        "w-resize",
        "nw-resize",
        "move",
    ],
    [
        "ns-resize",
        "ew-resize",
        "nesw-resize",
        "nwse-resize",
        "col-resize",
        "row-resize",
        "zoom-in",
        "zoom-out",
        "cell",
    ],
]


def ink(hexcode):
    ctx.set_source_rgb(*(byte / 255 for byte in bytes.fromhex(hexcode)))


def label(x, y, words, colour, size, align=0):
    ink(colour)
    ctx.set_font_size(size)
    ctx.move_to(x - align * ctx.text_extents(words).x_advance, y)
    ctx.show_text(words)


def draw(pack, phase):
    ctx.select_font_face("Dank Mono")
    ink("1b1c28")
    ctx.paint()
    label(32, 61, "Vampiric", "BD93F9", 38)
    label(32 + ctx.text_extents("Vampiric").x_advance, 61, " cursors", "FF79C6", 38)
    label(1168, 58, "190 names  ·  9 sizes  ·  2 animations", "F8F8F2", 19, 1)
    for row, names in enumerate(ROWS):
        y = 96 + row * 134
        ink("F8F8F2" if row % 2 else "282A36")
        ctx.rectangle(0, y, 1200, 134)
        ctx.fill()
        for i, name in enumerate(names):
            x = 88 + 128 * i
            number = phase if name in ("progress", "wait") else 0
            with ZipFile(pack / "hyprcursors" / (name + ".hlc")) as archive:
                image = cairo.ImageSurface.create_from_png(
                    io.BytesIO(archive.read(f"72-{number}.png"))
                )
            ctx.set_source_surface(image, x - 36, y + 14)
            ctx.paint()
            label(x, y + 112, name, "282A36" if row % 2 else "F8F8F2", 15, 0.5)


if __name__ == "__main__":
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1200, 632)
    ctx = cairo.Context(surface)
    draw(Path(sys.argv[1]), int(sys.argv[3]) if len(sys.argv) > 3 else 0)
    surface.write_to_png(sys.argv[2])

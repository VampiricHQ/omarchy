#!/usr/bin/env python3
"""Smoke-test both file formats and a full desktop round trip with isolated services."""

import json
import os
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
PACK = "Vampiric-Cursors"
SIZES = [24, 32, 36, 40, 48, 60, 64, 72, 96]

MOCK = """#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
home = Path.home()
session = home / "session.json"
env = json.loads(session.read_text())
gtk = home / "gtk"
args = sys.argv[1:]
match [Path(sys.argv[0]).name, *args]:
    case ["gsettings", "get", _, "cursor-size"]: print(32)
    case ["gsettings", "get", _, "cursor-theme"]: print(gtk.read_text())
    case ["gsettings", "set", _, "cursor-theme", value]: gtk.write_text(value)
    case ["hyprctl", "setcursor", value, "32"]: (home / "live").write_text(value)
    case ["systemctl", "--user", "show-environment", "--output=json"]: print(json.dumps(env))
    case ["systemctl", "--user", "set-environment", line]:
        key, value = line.split("=", 1)
        env[key] = value
    case ["systemctl", "--user", "unset-environment", key]: env.pop(key, None)
    case _: sys.exit("Unexpected desktop call")
session.write_text(json.dumps(env))
"""


def check_pack(pack):
    names = list((pack / "cursors").iterdir())
    assert len(names) == 190 and all(path.is_file() for path in names)
    originals = [path for path in names if not path.is_symlink()]
    assert len(originals) == 36
    for path in originals:
        data = path.read_bytes()
        count = 12 if path.name in ("wait", "progress") else 1
        assert data[:4] == b"Xcur" and struct.unpack_from("<I", data, 12)[0] == count * len(SIZES)
        with ZipFile(pack / "hyprcursors" / (path.name + ".hlc")) as archive:
            assert archive.testzip() is None
            meta = archive.read("meta.hl").decode().splitlines()
            for link in names:
                if link.is_symlink() and link.readlink() == Path(path.name):
                    assert f"define_override = {link.name}" in meta
            for i, n in enumerate(SIZES):
                frames = set()
                for phase in range(count):
                    _, dim, off = struct.unpack_from("<3I", data, 16 + 12 * (i * count + phase))
                    w, h, x, y, delay = struct.unpack_from("<5I", data, off + 16)
                    assert dim == n == w == h and x < n and y < n
                    assert delay == (84 if count == 12 else 0)
                    pixels = data[off + 36 : off + 36 + 4 * n * n]
                    assert set(pixels[3::4]) == {0, 255}
                    frames.add(pixels)
                    png = archive.read(f"{n}-{phase}.png")
                    assert struct.unpack_from(">2I", png, 16) == (n, n)
                assert len(frames) == count


def check_session(home):
    # Compile with the normal toolchain before switching to the disposable HOME.
    kit = home / "kit"
    kit.mkdir()
    binary = kit / "vampiric-cursor"
    subprocess.run(["blood", "build", "--offline", "-o", str(binary)], cwd=HERE, check=True)
    for name in ("install", "manage", "env.sh", "shapes.txt", "art.txt"):
        shutil.copy2(HERE / name, kit / name)
    services = home / "bin"
    services.mkdir()
    for name in ("systemctl", "hyprctl", "gsettings"):
        (services / name).write_text(MOCK)
        (services / name).chmod(0o755)
    env = {
        "HOME": str(home),
        "PATH": str(services) + ":" + os.environ["PATH"],
        "HYPRLAND_INSTANCE_SIGNATURE": "mock",
    }

    def run(*args, ok=True):
        proc = subprocess.run(args, check=False, cwd=kit, env=env, capture_output=True, text=True)
        assert (proc.returncode == 0) == ok, proc

    (home / "gtk").write_text("'Old GTK'")
    saved = {"HYPRCURSOR_THEME": "Old Hyprcursor", "UNRELATED": "do not store"}
    (home / "session.json").write_text(json.dumps(saved))
    state = home / ".local/state/omarchy"
    current = state / "current/theme.name"
    current.parent.mkdir(parents=True)
    current.write_text("vampiric")
    pack = home / ".local/share/icons" / PACK
    default = home / ".icons/default"
    run("./vampiric-cursor", "check")
    assert not (home / ".icons").exists() and not (home / ".local/share/icons").exists()
    run("./install")
    check_pack(pack)
    run("./install")
    run("./manage", "on")
    run("./manage", "on")
    assert (home / "gtk").read_text() == repr(PACK)
    assert (home / "live").read_text() == PACK
    assert default.readlink() == pack / "fallback"
    assert "UNRELATED" not in (state / "vampiric-cursor/previous.json").read_text()
    previous = state / "vampiric-cursor/previous.json"
    old_snapshot = {
        "gtk": "'Old GTK'",
        "session": {"HYPRCURSOR_THEME": "Old Hyprcursor", "XCURSOR_THEME": None},
        "legacy": True,
    }
    assert json.loads(previous.read_text()) == old_snapshot
    previous.write_text(json.dumps(old_snapshot) + "\n")
    run(
        "sh",
        "-eu",
        "-c",
        '. ./env.sh; test "$HYPRCURSOR_THEME" = Vampiric-Cursors && test "$XCURSOR_THEME" = Vampiric-Cursors',
    )
    current.write_text("other")
    run("sh", "-eu", "-c", '. ./env.sh; test -z "${HYPRCURSOR_THEME:-}${XCURSOR_THEME:-}"')
    run("./manage", "off")
    run("./manage", "off")
    assert (home / "gtk").read_text() == "'Old GTK'"
    assert (home / "live").read_text() == "Old Hyprcursor"
    assert json.loads((home / "session.json").read_text()) == saved
    assert not default.is_symlink()
    default.symlink_to("user-owned")
    run("./manage", "on")
    (home / "gtk").write_text("'Manual selection'")
    run("./manage", "off")
    assert (home / "gtk").read_text() == "'Manual selection'"
    assert default.readlink() == Path("user-owned")
    (pack / "index.theme").write_text("edited")
    run("./vampiric-cursor", "check", ok=False)
    run("./install", ok=False)
    assert (pack / "index.theme").read_text() == "edited"


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        check_session(Path(temp))
    print("Cursor files, login, switching, restore and conflict tests passed.")

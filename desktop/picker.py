"""Shared logo selectors and the Omarchy Appearance menu."""
import json
import os
from pathlib import Path
import re
import tempfile

HOME = Path.home()
STATE = HOME / ".local/state/omarchy/vampiric"
MENU = HOME / ".config/omarchy/extensions/omarchy-menu.jsonc"
PREFIX = "appearance.vampiric"
MARKS = {
    "vampiric-tech": "Vampiric Tech",
    "vampiric-web": "Vampiric Web",
    "vampiric-cli": "Vamp CLI",
    "vampiric-cloud": "Vampiric Cloud",
    "hemocortex": "Hemocortex",
    "vampiric-site": "vampiric.dev",
    "vampiriccloud-site": "vampiric.cloud",
    "hemocortex-site": "hemocortex.com",
    "original-vampiric": "Original Web",
    "original-vampiric-tech": "Original Tech",
    "original-vampiric-cloud": "Original Cloud",
    "original-vampiric-cloud-sky": "Original Cloud · Sky",
    "original-hemocortex": "Original Hemocortex",
    "original-hemocortex-tidepool": "Original Hemocortex · Tidepool",
    "original-hemocortex-skim": "Original Hemocortex · Skim",
}
SCENES = {
    "twilight": "Twilight", "midnight": "Midnight", "nightfall": "Nightfall",
    "archive": "The Archive", "observatory": "The Observatory",
    "tidepool": "Keep", "night-shift": "Night Shift",
    "stargazer": "Stargazer", "moonrise": "Moonrise", "vault": "The Vault",
    "cathedral": "The Cathedral",
    "flight": "Flight", "terminal": "Terminal", "skyfall": "Skyfall", "sanctum": "Sanctum",
}


def selection(target):
    file = STATE / (target + "-logo")
    return file.read_text().strip() if file.is_file() else "vampiric-tech still"


def artwork(name, mode):
    if name not in MARKS or mode not in ("still", "animated"):
        raise ValueError("Unknown logo or motion setting")
    suffix = "-animated" if mode == "animated" else ""
    return Path(__file__).resolve().parents[1] / "logo/marks" / (name + suffix + ".svg")


def rows():
    result = {PREFIX: {"label": "Vampiric Theme", "icon": "", "important": True}}
    cmd = '"$HOME/.local/bin/vampiric-theme"'
    failed = ' || notify-send -u critical "Vampiric" "Could not apply this choice"'
    for key, label in (("bar", "Top bar logo"), ("launcher", "Launcher logo")):
        parent = f"{PREFIX}.{key}"
        result[parent] = {"label": label, "icon": ""}
        for name, title in MARKS.items():
            section = parent + "." + name
            result[section] = {"label": title, "description": label, "aliases": [name]}
            for mode in ("still", "animated"):
                result[section + "." + mode] = {
                    "label": mode.capitalize(), "description": f"{label} · {title}",
                    "action": f"{cmd} logo {key} {name} {mode}" + failed,
                    "checked": f'[[ "$(cat "$HOME/.local/state/omarchy/vampiric/{key}-logo")" = "{name} {mode}" ]]',
                }
    parent = PREFIX + ".wallpapers"
    result[parent] = {"label": "Wallpapers", "icon": ""}
    for name, title in SCENES.items():
        section = parent + "." + name
        result[section] = {"label": title, "icon": ""}
        for orientation, suffix in (("landscape", ""), ("portrait", " · Portrait")):
            for mode, label in (("still", "Still"), ("loop", "Animated"), ("auto", "Auto")):
                result[f"{section}.{orientation}-{mode}"] = {
                    "label": label + suffix, "description": title,
                    "action": f"{cmd} vampiric && {cmd} {name} {mode} {orientation}" + failed,
                }
    return result


def parse(text):
    # Match Omarchy's full-line comments and trailing commas.
    flat = re.sub(r"^\s*//[^\n]*", "", text, flags=re.M)
    data = json.loads(re.sub(r",(\s*[}\]])", r"\1", flat))
    if not isinstance(data, dict) or "items" in data:
        raise ValueError("Expected a flat Omarchy extensions object")
    return data


def menu(operation):
    """Append only missing keys. Preserve all unrelated text, including comments."""
    if MENU.is_symlink():
        raise ValueError("Refusing to replace a linked menu")
    raw = MENU.read_text() if MENU.exists() else "{}\n"
    begin = "\n  // Begin Vampiric picker\n"
    end = "\n  // End Vampiric picker\n"
    head, start, tail = raw.partition(begin)
    if start:
        block, stop, rest = tail.partition(end)
        if not stop or start in rest or stop in rest:
            raise ValueError("Incomplete Vampiric menu block")
        saved = STATE / "picker-menu"
        if not saved.exists() or saved.read_text() != block:
            raise ValueError("Keeping customized Vampiric menu entries")
        base = head + rest
    else:
        base = raw
    existing = parse(base)
    result = base
    if operation != "remove":
        missing = {k: v for k, v in rows().items() if k not in existing}
        if missing:
            head, close, rest = base.rpartition("}")
            prefix = "," if existing and not re.sub(r"^\s*//[^\n]*", "", head, flags=re.M).rstrip().endswith(",") else ""
            block = prefix + json.dumps(missing, ensure_ascii=False, indent=2)[1:-1]
            result = head + begin + block + end + close + rest
            if parse(result) != {**existing, **missing}:
                raise ValueError("Cannot safely merge this menu")
    if operation == "check" or raw == result:
        return
    MENU.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=MENU.parent, delete=False) as out:
        out.write(result)
    draft = Path(out.name)
    try:
        if MENU.exists():
            if MENU.read_text() != raw:
                raise ValueError("Menu changed during installation")
            draft.chmod(MENU.stat().st_mode & 0o777)
        os.replace(draft, MENU)
        if operation == "install":
            (STATE / "picker-menu").write_text(block)
        else:
            (STATE / "picker-menu").unlink(missing_ok=True)
    finally:
        draft.unlink(missing_ok=True)

#!/usr/bin/env python3
"""Exercise the installed theme, including the actual release/apply scripts.

Only the Omarchy shell, desktop preferences and T3 CLI are simulated. Run as a
normal user. All settings, hook paths and state live inside a disposable home.
"""

import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HELPERS = ["obsidian", "grok", "grok-bot", "browser", "splash", "herdr-machines"]

MOCK = r"""#!/usr/bin/python3
import json, os, shutil, subprocess, sys
from pathlib import Path

home = Path.home()
cfg = home / ".config/omarchy"
current = home / ".local/state/omarchy/current"
hooks = cfg / "hooks/theme-set.d"
prefs = home / "preferences.json"
data = json.loads(prefs.read_text())
themes = Path(os.environ["T3CODE_HOME"]) / "userdata/themes"
command = [Path(sys.argv[0]).name, *sys.argv[1:]]
with (home / "commands").open("a") as events:
    print(json.dumps(command), file=events)


def symlink(path, target):
    assert target.exists(), target
    if path.is_symlink():
        path.unlink()
    path.symlink_to(target)


match command:
    case ["omarchy", "plugin", "validate", path]:
        assert json.loads((Path(path) / "manifest.json").read_text())["id"] == "vampiric.logo"
    case ["omarchy", "hook", "install", "theme-set", path]:
        shutil.copy2(path, hooks / Path(path).name)
    case ["omarchy-shell", "shell", "rescanPlugins"]:
        pass
    case ["omarchy-shell", "shell", "toggle", "omarchy.menu", payload]:
        assert json.loads(payload) == {"menu": "appearance.vampiric"}
    case ["omarchy", "icons", "current", "--id"]:
        print((current / "icons.name").read_text().strip())
    case ["omarchy", "icons", "set", name]:
        (current / "icons.name").write_text(name + "\n")
    case ["omarchy", "theme", "bg", "set", path]:
        symlink(current / "background", Path(path))
    case ["omarchy", "theme", "set", name]:
        assert os.environ.get("OMARCHY_THEME_WAIT") == "1"
        (current / "theme.name").write_text(name + "\n")
        symlink(current / "theme", cfg / "themes" / name)
        symlink(current / "background", next((current / "theme/backgrounds").glob("*.png")))
        # Ordinary Omarchy calls these commands on a theme change. They must
        # resolve to the switcher's local-only shims for every direction.
        for suffix in json.loads(os.environ["TEST_HELPERS"]):
            subprocess.run(["omarchy-theme-set-" + suffix], check=True)
        for hook in sorted(hooks.iterdir()):
            subprocess.run(["bash", hook, name], check=True)
        sys.exit(0)
    case ["dconf", "read", "/org/gnome/desktop/interface/icon-theme"]:
        print(repr(data["icon-theme"]))
    case ["gsettings", "get", "org.gnome.desktop.interface", key]:
        print(repr(data[key]))
    case ["gsettings", "set", "org.gnome.desktop.interface", key, value]:
        assert key in ("icon-theme", "cursor-theme")
        data[key] = value.strip("'")
    case ["hyprctl", "setcursor", cursor, "32"]:
        data["cursor-live"] = cursor
    case ["systemctl", "--user", "show-environment", "--output=json"]:
        print(json.dumps(data["session"]))
    case ["systemctl", "--user", "set-environment", pair]:
        key, value = pair.split("=", 1)
        data["session"][key] = value
    case ["systemctl", "--user", "unset-environment", key]:
        data["session"].pop(key, None)
    case ["t3", "theme", "show"]:
        print('Environment theme: "' + data["t3"] + '"')
        print("Appearance: dark")
    case ["t3", "theme", "set", arg]:
        if Path(arg).is_file():
            assert Path(arg).name == "vampiric.json"
            shutil.copyfile(arg, themes / "vampiric.json")
            data["t3"] = "vampiric"
        else:
            data["t3"] = arg
    case ["t3", "theme", "clear"]:
        data["t3"] = ""
    case ["mock-menu", name]:
        shell = cfg / "shell.json"
        doc = json.loads(shell.read_text())
        logo = doc["bar"]["layout"]["left"][0]
        assert logo["id"] in ("maplepreneur.logo", "omarchy.menu"), logo
        logo["id"] = "maplepreneur.logo" if name == "maplepreneur" else "omarchy.menu"
        shell.write_text(json.dumps(doc))
    case ["mock-maple", name]:
        # At this point the release hook must already have removed Vampiric.
        assert (current / "icons.name").read_text().strip() != "vampiric"
        assert data["cursor-theme"] != "Vampiric-Cursors"
        assert "vampiric-desktop" not in (cfg / "shell.json").read_text()
        maple = name == "maplepreneur"
        (current / "icons.name").write_text(("maplepreneur" if maple else "papercraft") + "\n")
        data["icon-theme"] = "Maplepreneur" if maple else "Adwaita"
        data["cursor-theme"] = data["cursor-live"] = "Maplepreneur-Noir" if maple else "Vimix"
    case _:
        (home / "unexpected").write_text(str(command))
        sys.exit("Unexpected mock command " + str(command))
prefs.write_text(json.dumps(data))
"""


def exercise(home):
    # Compile once. The installed commands see no Python or Blood on PATH.
    binaries = home / "build"
    binaries.mkdir()
    subprocess.run([REPO / "bin/build", binaries], check=True)
    tools = home / "mock-bin"
    cfg = home / ".config/omarchy"
    state = home / ".local/state/omarchy"
    current = state / "current"
    runtime = home / ".local/share/omarchy-vampiric"
    hooks = cfg / "hooks/theme-set.d"
    switch = home / ".local/bin/vampiric-theme"
    t3home = home / "custom t3"
    themes = t3home / "userdata/themes"
    for folder in (current, hooks, tools, themes):
        folder.mkdir(parents=True)
    # Whitelist tools so missing mocks cannot reach a real desktop service.
    for utility in (
        "bash",
        "env",
        "sed",
        "cat",
        "flock",
        "readlink",
        "basename",
        "dirname",
        "cp",
        "mkdir",
        "touch",
        "rm",
        "date",
        "head",
        "mv",
    ):
        (tools / utility).symlink_to(Path("/usr/bin") / utility)
    names = [
        "omarchy",
        "omarchy-shell",
        "gsettings",
        "dconf",
        "systemctl",
        "hyprctl",
        "t3",
        "mock-maple",
        "mock-menu",
        *["omarchy-theme-set-" + n for n in HELPERS],
    ]
    for name in names:
        binary = tools / name
        binary.write_text(MOCK)
        binary.chmod(0o755)
    (hooks / "20-maplepreneur-icons").write_text('exec mock-maple "$1"\n')
    (hooks / "theme-bar-logo.hook").write_text('exec mock-menu "$1"\n')
    env = {
        "HOME": str(home),
        "PATH": str(tools),
        "T3CODE_HOME": str(t3home),
        "TEST_HELPERS": json.dumps(HELPERS),
        "HYPRLAND_INSTANCE_SIGNATURE": "test",
        "XDG_DATA_HOME": str(home / ".local/share"),
    }

    def run(*command, success=True):
        if command == (REPO / "install",):
            command = (binaries / "vampiric-theme", "--install", REPO)
        result = subprocess.run(
            command, check=False, env=env, cwd=home, text=True, capture_output=True, timeout=45
        )
        assert not (home / "unexpected").exists(), (home / "unexpected").read_text()
        if (result.returncode == 0) != success:
            log = state / "vampiric/transition.log"
            raise AssertionError(
                (command, result.stdout, result.stderr, log.read_text() if log.exists() else "")
            )
        return result.stdout

    def settings():
        return json.loads((home / "preferences.json").read_text())

    def bar():
        return json.loads((cfg / "shell.json").read_text())["bar"]["layout"]

    before = {
        "icon-theme": "Maplepreneur",
        "cursor-theme": "Maplepreneur-Noir",
        "cursor-live": "Maplepreneur-Noir",
        "cursor-size": 32,
        "t3": "maplepreneur-winter",
        "session": {"HYPRCURSOR_THEME": "Vimix", "OTHER": "keep"},
    }
    layout = {
        "left": [{"id": "maplepreneur.logo", "custom": True}, "omarchy.workspaces"],
        "right": [
            {"id": "omarchy.audio", "volume": 12},
            {"id": "omarchy.clock", "format": "HH:mm"},
            {"id": "omarchy.bluetooth", "source": "custom.qml"},
        ],
    }
    (cfg / "shell.json").write_text(json.dumps({"bar": {"layout": layout}}))
    menu_file = cfg / "extensions/omarchy-menu.jsonc"
    menu_file.parent.mkdir(parents=True)
    old_menu = '// Keep my other menus\n{\n  "appearance.maplepreneur": {"label":"Maplepreneur"},\n  "appearance.vampiric": {"label":"Vampiric Theme"},\n}\n'
    menu_file.write_text(old_menu)
    (home / "preferences.json").write_text(json.dumps(before))
    (current / "theme.name").write_text("maplepreneur\n")
    (current / "icons.name").write_text("maplepreneur\n")
    for name in ("maplepreneur", "other"):
        folder = cfg / "themes" / name / "backgrounds"
        folder.mkdir(parents=True)
        (folder / "original.png").write_bytes(b"preserve")
    (current / "background").symlink_to(cfg / "themes/maplepreneur/backgrounds/original.png")
    (themes / "maplepreneur-winter.json").write_text("preserve")
    install = REPO / "install"

    # Existing paths and initial T3 collisions should stop before writing files.
    for path in (themes / "vampiric.json", hooks / "zz-vampiric-apply", switch):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("keep")
        run(install, success=False)
        assert path.read_text() == "keep" and not runtime.exists()
        path.unlink()
    for directory in (
        cfg / "icons/vampiric",
        home / ".local/share/icons/Vampiric",
        state / "vampiric-desktop/bar",
    ):
        directory.mkdir(parents=True)
        custom = directory / "personal.svg"
        custom.write_text("preserve")
        run(install, success=False)
        assert custom.read_text() == "preserve"
        assert not switch.exists() and not runtime.exists()
        assert not (hooks / "zz-vampiric-apply").exists()
        assert not (state / "vampiric/installed.json").exists()
        custom.unlink()
        directory.rmdir()
    run(install)
    assert not list(runtime.rglob("*.py"))
    assert switch.read_bytes()[:4] == b"\x7fELF"
    assert len(run(switch, "scenes").splitlines()) == 15
    # Upgrade a prior installation with both original and edited scripts.
    ledger = state / "vampiric/installed.json"
    inventory = json.loads(ledger.read_text())
    obsolete = runtime / "bin/grok_bot.py"
    customized = runtime / "desktop/art.py"
    for script in (obsolete, customized):
        script.write_bytes(b"old script")
        inventory[str(script)] = hashlib.sha256(script.read_bytes()).hexdigest()
    ledger.write_text(json.dumps(inventory))
    customized.write_bytes(b"my edits")
    run(install)
    assert not obsolete.exists() and customized.read_bytes() == b"my edits"
    assert str(customized) not in json.loads(ledger.read_text())
    customized.unlink()
    assert bar() == layout and settings() == before
    bot = (switch, "grok-bot")
    pack = cfg / "themes/vampiric/grok-bot"
    assert "Verified" in run(*bot, "verify")
    assert "dot" in run(*bot, "list")
    assert "vampiric-theme grok-bot restore" in run(*bot, "prompt")
    assert run(*bot, "path", "dot", "gif").strip() == str(pack / "dot.gif")
    run(*bot, "path", "../dot", success=False)
    export = home / "Recovered artwork"
    run(*bot, "restore", export)
    assert (export / "dot.png").read_bytes() == (pack / "dot.png").read_bytes()
    run(*bot, "restore", "Another copy", "--from", export.name)
    assert (home / "Another copy/SHA256SUMS").read_bytes() == (pack / "SHA256SUMS").read_bytes()
    run(*bot, "restore", export, success=False)
    (export / "dot.png").write_bytes(b"edited")
    run(*bot, "restore", "--from", export, success=False)
    assert not (home / "Downloads").exists()
    assert bar() == layout and settings() == before
    assert (current / "theme.name").read_text().strip() == "maplepreneur"
    app = home / ".local/share/applications/vampiric-theme.desktop"
    assert "Exec=vampiric-theme picker" in app.read_text()
    run(switch, "picker")
    import re
    menu = json.loads(re.sub(r",(\s*})", r"\1", re.sub(r"^\s*//[^\n]*", "", menu_file.read_text(), flags=re.M)))
    assert menu["appearance.maplepreneur"]["label"] == "Maplepreneur"
    marks = ["vampiric-web","vampiric-tech","vampiric-cli","hemocortex","vampiric-cloud",
             "vampiric-site","vampiriccloud-site","hemocortex-site",
             "original-vampiric","original-vampiric-tech","original-vampiric-cloud",
             "original-vampiric-cloud-sky","original-hemocortex","original-hemocortex-tidepool","original-hemocortex-skim"]
    assert menu["appearance.vampiric.wallpapers.tidepool"]["label"] == "Keep"
    assert menu["appearance.vampiric.wallpapers.vault"]["label"] == "The Vault"
    assert menu["appearance.vampiric.wallpapers.cathedral"]["label"] == "The Cathedral"
    for target in ("bar", "launcher"):
        for name in marks:
            for mode in ("still", "animated"):
                action = menu[f"appearance.vampiric.{target}.{name}.{mode}"]["action"]
                assert f"logo {target} {name} {mode}" in action
                suffix = "-animated" if mode == "animated" else ""
                art = Path(f"marks/{name}{suffix}.svg")
                destination = cfg / "plugins/vampiric.logo" if target == "bar" else runtime / "logo"
                assert (destination / art).read_bytes() == (REPO / "logo" / art).read_bytes()
    run(switch, "logo", "bar", "hemocortex", "animated")
    run(switch, "logo", "launcher", "original-vampiric-cloud", "animated")
    run(install)
    assert (state / "vampiric/bar-logo").read_text().strip() == "hemocortex animated"
    assert (cfg / "icons/vampiric/t3code.svg").read_bytes() == (REPO / "logo/marks/original-vampiric-cloud-animated.svg").read_bytes()
    assert bar() == layout and settings() == before
    run(switch, "logo", "launcher", "../custom", "animated", success=False)
    run(switch, "logo", "launcher", "vampiric-tech", "still")
    assert switch.is_symlink() and switch.resolve().is_file()
    assert (home / ".local/share/icons/Vampiric-Cursors/cursors/left_ptr").read_bytes()[
        :4
    ] == b"Xcur"
    assert (cfg / "icons/vampiric/t3-code.svg").is_file()
    assert not (cfg / "icons/vampiric/obsidian.svg").exists()
    assert not (cfg / "icons/vampiric/grok-bot.svg").exists()
    run(switch, "midnight", success=False)
    run(switch, "nightfall", success=False)
    run(switch, "archive", success=False)
    run(switch, "observatory", success=False)
    run(switch, "invalid", success=False)
    run(switch)
    run(switch, "vampiric")
    now = settings()
    assert now["t3"] == "vampiric" and now["icon-theme"] == "Vampiric"
    assert now["cursor-theme"] == now["cursor-live"] == "Vampiric-Cursors"
    assert now["session"] == {
        "XCURSOR_THEME": "Vampiric-Cursors",
        "HYPRCURSOR_THEME": "Vampiric-Cursors",
        "OTHER": "keep",
    }
    assert (current / "icons.name").read_text().strip() == "vampiric"
    assert (themes / "vampiric.png").read_bytes() == (
        REPO / "backgrounds/5-observatory.png"
    ).read_bytes()
    assert (themes / "vampiric.json").read_bytes() == (REPO / "t3/vampiric.json").read_bytes()
    assert len(bar()["left"]) == 1
    assert bar()["right"][-1]["id"] == "vampiric.logo" and bar()["right"][-1]["custom"]
    assert (cfg / "icons/vampiric/t3code.svg").read_bytes() == (REPO / "logo/mark.svg").read_bytes()
    assert Path(bar()["right"][0]["source"]).is_file()
    assert bar()["right"][2] == layout["right"][2]
    for name in ("vampiric-cli", "vampiric-cloud", "hemocortex", "original-hemocortex-tidepool", "original-hemocortex-skim",
                 "vampiric-site", "vampiriccloud-site", "hemocortex-site"):
        bar_choice = (state / "vampiric/bar-logo").read_text()
        run(switch, "logo", "launcher", name, "animated")
        svg = REPO / f"logo/marks/{name}-animated.svg"
        for alias in ("t3code", "Vampiric", "omarchy"):
            assert (cfg / f"icons/vampiric/{alias}.svg").read_bytes() == svg.read_bytes()
        assert (state / "vampiric/bar-logo").read_text() == bar_choice
        clip = Path(f"marks/{name}-animated.webp")
        assert (cfg / "plugins/vampiric.logo" / clip).read_bytes() == (REPO / "logo" / clip).read_bytes()
        for mode in ("animated", "still"):
            run(switch, "logo", "bar", name, mode)
            assert (state / "vampiric/bar-logo").read_text().strip() == f"{name} {mode}"
            assert (state / "vampiric/launcher-logo").read_text().strip() == f"{name} animated"
    for name, stem in (
        ("twilight", "1-twilight"),
        ("midnight", "2-midnight"),
        ("nightfall", "3-nightfall"),
        ("archive", "4-archive"),
        ("hemocortex", "4-archive"),
        ("observatory", "5-observatory"),
        ("vampiric-tech", "5-observatory"),
        ("tidepool", "6-tidepool"),
        ("skim", "6-tidepool"),
        ("keep", "6-tidepool"),
        ("night-shift", "7-night-shift"),
        ("stargazer", "8-stargazer"),
        ("moonrise", "9-moonrise"),
        ("vault", "10-vault"),
        ("cathedral", "11-cathedral"),
        ("flight", "12-flight"),
        ("terminal", "13-terminal"),
        ("skyfall", "14-skyfall"),
        ("sanctum", "15-sanctum"),
    ):
        run(switch, name)
        assert (current / "background").readlink() == current / f"theme/backgrounds/{stem}.png"
        portraits = current / "theme/backgrounds/portraits"
        assert (portraits / f"{stem}.png").is_file()
        assert (portraits / "loops" / f"{stem}.mp4").is_file()
        for mode, sub, ext in (
            ("loop", "backgrounds/loops", "mp4"),
            ("still", "stills", "png"),
            ("auto", "backgrounds", "png"),
        ):
            run(switch, name, mode)
            assert str((current / "background").readlink()).endswith(f"/{sub}/{stem}.{ext}")
            run(switch, name, mode, "portrait")
            assert (current / "background").readlink().parent.name == ("loops" if mode == "loop" else "portraits")
            slug = stem.split("-", 1)[1]
            action = menu[f"appearance.vampiric.wallpapers.{slug}.portrait-{mode}"]["action"]
            assert f"{slug} {mode} portrait" in action
        run(switch, name, "invalid", success=False)
        status = run(switch, "status")
        assert "Desktop  vampiric" in status and f"Scene    {stem}.png" in status
    run(switch, "toggle")
    assert bar() == layout and settings() == before
    assert (current / "theme.name").read_text().strip() == "maplepreneur"
    assert not (home / ".icons/default").is_symlink()
    run(install)
    saved_theme = (themes / "vampiric.json").read_bytes()
    (themes / "vampiric.json").write_text("user customisation")
    run(install, success=False)
    assert (themes / "vampiric.json").read_text() == "user customisation"
    (themes / "vampiric.json").write_bytes(saved_theme)
    # T3 changes made during a Vampiric session belong to the user.
    run(switch, "vampiric")
    prefs = settings()
    prefs["t3"] = "ocean"
    (home / "preferences.json").write_text(json.dumps(prefs))
    run(switch, "maplepreneur")
    assert settings() == dict(before, t3="ocean")
    # Return to an arbitrary desktop. The switch is not hardcoded to Maplepreneur.
    (current / "theme.name").write_text("other\n")
    run(switch)
    run(switch, "back")
    assert (current / "theme.name").read_text().strip() == "other"
    run(switch, "maplepreneur")
    # A machine without a T3 profile can still use the desktop. The hook
    # must not create a new T3 account directory or change any T3 preference.
    env["T3CODE_HOME"] = str(home / "no t3")
    run(switch)
    assert settings()["t3"] == "ocean" and not (home / "no t3").exists()
    run(switch)
    env["T3CODE_HOME"] = str(t3home)
    # Edited installed files must survive failed updates and removal.
    colour = cfg / "themes/vampiric/colors.toml"
    colour.write_text("custom palette")
    run(install, success=False)
    assert colour.read_text() == "custom palette"
    run(switch, "vampiric")
    run(install, "--uninstall")
    assert menu_file.read_text() == old_menu
    assert not app.exists()
    assert bar() == layout and settings() == dict(before, t3="ocean")
    assert colour.read_text() == "custom palette"
    assert not switch.is_symlink() and not runtime.exists()
    assert not (cfg / "themes/vampiric/backgrounds").exists()
    assert not pack.exists()
    assert not (cfg / "icons/vampiric").exists()
    assert not (home / ".local/share/icons/Vampiric-Cursors").exists()
    assert not (home / ".icons/Vampiric-Cursors").is_symlink()
    assert (themes / "vampiric.json").is_file()
    assert (themes / "maplepreneur-winter.json").read_text() == "preserve"
    assert sorted(p.name for p in hooks.iterdir()) == [
        "20-maplepreneur-icons",
        "theme-bar-logo.hook",
    ]
    assert (cfg / "themes/maplepreneur/backgrounds/original.png").read_bytes() == b"preserve"
    print(
        "Passed installed switcher, T3, exclusions, scenes, restore, reinstall, conflicts and removal."
    )


if __name__ == "__main__":
    if os.geteuid() == 0:
        raise SystemExit("Use a regular user to test the desktop installer.")
    with tempfile.TemporaryDirectory(prefix="Vampiric switch ", dir="/tmp") as folder:
        exercise(Path(folder))

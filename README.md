# Vampiric for Omarchy

A moonlit desktop for [Vampiric Web](https://github.com/maplepreneur/vampiric-web), the open-source web framework experiment for Blood. Switch to the castle for a coding session and return to your previous desktop with the same command.

![Twilight, a castle on a lake beneath a pink sky](backgrounds/1-twilight.png)

[Twilight loop](backgrounds/loops/1-twilight.mp4) · [Midnight loop](backgrounds/loops/2-midnight.mp4) · [Nightfall loop](backgrounds/loops/3-nightfall.mp4) · [Portrait versions](backgrounds/portraits/) · [All icons](desktop/README.md) · [Cursor pack](cursor/README.md)

## Install

Tested on Omarchy 4.6.1 with the Quickshell bar. Use a normal desktop account with Bash, Python 3.11+, Git, flock, gsettings and dconf. T3 Code and the Omarchy Wallpaper Engine (OWE) are optional. The theme uses your current terminal font. The T3 design prefers a locally installed Dank Mono and falls back to monospace. No fonts are bundled.

```sh
git clone https://github.com/maplepreneur/omarchy-vampiric-theme.git
cd omarchy-vampiric-theme
./install
vampiric-theme
```

Review [install](install) and [the switcher](bin/vampiric-theme) before running them. The installer copies the palette, backgrounds, generated icons, cursor, menu plugin and two ordered hooks under your home directory. It leaves the current theme active. If your shell lacks `~/.local/bin` on its path, run `~/.local/bin/vampiric-theme`.

## Switch

| Command | Result |
| --- | --- |
| `vampiric-theme` | Toggle between Vampiric and the theme you came from |
| `vampiric-theme vampiric` | Enter Vampiric |
| `vampiric-theme maplepreneur` | Select an existing Maplepreneur installation |
| `vampiric-theme back` | Return to the saved desktop |
| `vampiric-theme midnight` | Switch to the snowy castle |
| `vampiric-theme twilight` | Return to the lakeside castle |
| `vampiric-theme nightfall` | Choose the Vampiric Cloud scene with bats crossing the full moon |
| `vampiric-theme nightfall loop` | Play the Nightfall video directly |
| `vampiric-theme twilight still` | Choose a still without an associated video |
| `vampiric-theme midnight loop` | Select the video directly |
| `vampiric-theme status` | Show the current scene, desktop, icons, cursor and T3 theme |

Switch to Vampiric before choosing a scene. All three scenes accept `auto`, `still` or `loop`. The default, `auto`, selects a still paired with a 12-second video. OWE controls playback, including pausing while the desktop is covered. Each scene also includes a separate 2160 × 3840 portrait framing for a per-monitor renderer. A shared renderer may crop the landscape version.

Click the winged V for the Omarchy menu, right-click for a terminal or middle-click to return. If you have a custom menu widget, its slot stays yours.

![Midnight, snow falling at the castle entrance](backgrounds/2-midnight.png)

## What changes

The dark Dracula palette uses Night for the canvas, Lilac for structure, Pink for the active action and Cyan for focus. The smooth winged V stays readable at menu size. The landscapes use pixel art for window light, clouds and reflections.

![Animated examples of the status icons](desktop/states.gif)

- [Desktop](desktop/README.md) supplies 177 app and file symbols, status artwork and local renderers for supported bar widgets. The installer preserves their controls and leaves unsupported plugins in place. Some applications cache launcher icons until reopened.
- [Cursor](cursor/README.md) provides 36 shapes in nine sizes with animated wait states. If a compatible Maplepreneur Noir pack is already installed, the local build preserves its exact outlines and hotspots. The standalone pack has original artwork.
- [T3 Code](t3/vampiric.json) uses a dim castle background and separate editor, terminal and conversation colours. The hook uses the supported `t3 theme` commands and restores the previous selection on exit. If you choose another T3 theme by hand, it stays selected.
- The switcher skips Omarchy’s Obsidian, Grok, managed browser, boot splash and remote machine helpers for this invocation. Grok Bot and Obsidian have no Vampiric icon overrides. Use the switcher for those exclusions. A direct `omarchy theme set` follows Omarchy’s own app settings.
- The previous desktop and T3 selection are local. Maplepreneur, its private settings and any account data are outside this repository.

## Update or remove

Return to your previous desktop before updating. The installer checks existing files for local changes and stops on conflicts.

```sh
vampiric-theme back
git pull --ff-only
./install
```

Run `./install --uninstall` from the checkout to return and remove managed integrations. Edited files, the published T3 preset and local history are retained. For a hook error see `~/.local/state/omarchy/vampiric/transition.log`. After a shell upgrade reinstall to regenerate widget copies from the locally installed plugins.

## Checks and sources

```sh
omarchy agent look theme "$PWD"
omarchy plugin validate "$PWD/logo"
python3 tests/switch.py
python3 desktop/test.py
python3 cursor/test.py
uv run motion/verify.py
```

The first three Python tests use isolated settings. Node runs the bar state checks. The motion tests need FFmpeg and ffprobe. The [wallpaper source guide](motion/README.md) covers all nine layers and the animation renderer.

[MIT](LICENSE). See the [desktop credits](desktop/README.md#credits) and [castle artwork notice](artwork/LICENSE). Third-party marks belong to their respective owners.

# Vampiric for Omarchy

Drift past the clock tower aboard Nightliner, watch a ruby rise from the pages of Grimoire or follow bats over a moonlit viaduct in Flight. Vampiric pairs 17 animated 4K scenes with a dark lilac palette, responsive bar icons and a matching cursor. One command takes you back to your previous desktop.

**[Preview the scenes on Vampiric.tech](https://vampiric.tech/omarchy/)** · [Install](#install) · [Switch back](#switch-back-or-remove) · [Grok Bot portraits](#grok-bot-portraits)

[![The Cathedral reflected in a moonlit lake](docs/previews/cathedral.webp)](https://vampiric.tech/omarchy/)

| [Nightliner](backgrounds/loops/16-nightliner.mp4) | [Grimoire](backgrounds/loops/17-grimoire.mp4) |
| --- | --- |
| [![A gold and lilac airship beside a moonlit clock tower](docs/previews/nightliner.webp)](backgrounds/16-nightliner.png) | [![A faceted ruby drop floating above an open spellbook](docs/previews/grimoire.webp)](backgrounds/17-grimoire.png) |

| [Flight](backgrounds/loops/12-flight.mp4) | [Terminal](backgrounds/loops/13-terminal.mp4) | [Skyfall](backgrounds/loops/14-skyfall.mp4) | [Sanctum](backgrounds/loops/15-sanctum.mp4) |
| --- | --- | --- | --- |
| [![Bats crossing a viaduct](docs/previews/flight.webp)](backgrounds/12-flight.png) | [![A candlelit study](docs/previews/terminal.webp)](backgrounds/13-terminal.png) | [![Waterfalls under a floating island](docs/previews/skyfall.webp)](backgrounds/14-skyfall.png) | [![Stained glass and violet server racks](docs/previews/sanctum.webp)](backgrounds/15-sanctum.png) |

## Install

Use your regular desktop account on Omarchy with the Quickshell bar. The installer builds three native programs with [Blood 0.0.28](https://github.com/anomalyco/blood#get-started). Have Git, Clang, zlib, Bash, `gsettings` and `dconf` available. If you already use another Blood version, run `blood toolchain install 0.0.28` to add the pinned version.

```sh
git clone --depth 1 https://github.com/VampiricHQ/omarchy.git
cd omarchy
./install
vampiric-theme
```

**Only the last command changes the active desktop.** The [installer](runtime/install.blood) checks for conflicts and writes under your home directory. The artwork ships in the checkout. After installation, the theme runs without a compiler. If your shell cannot find the command, use `~/.local/bin/vampiric-theme`.

Tested with Omarchy 4.6.1. Omarchy Wallpaper Engine (OWE) enables video playback. T3 Code is optional. The desktop keeps your font and the T3 preset falls back to monospace when Dank Mono is unavailable.

## Pick a scene

Open **Appearance → Vampiric Theme → Wallpapers** or search for **Vampiric Theme** in the launcher. From a terminal, switch to Vampiric first, then try these commands.

```sh
vampiric-theme vampiric
vampiric-theme nightliner loop
vampiric-theme terminal still
vampiric-theme grimoire loop portrait
vampiric-theme scenes
```

Each scene has a **3840 × 2160** landscape and a separate **2160 × 3840** portrait composition. Both have a still and a silent 12-second loop.

| Mode | What happens |
| --- | --- |
| `auto` | The default selects a PNG paired with a video. OWE controls playback. |
| `still` | Selects the image alone, even when motion is enabled. |
| `loop` | Selects the MP4 directly. Append `portrait` for a vertical screen. |

[Browse all 34 stills and their loops](motion/README.md). The picker calls `tidepool` **Keep**. Both `keep` and `skim` still work. Use `hemocortex` for The Archive and `vampiric-tech` for The Observatory.

## Make it yours

![A row of bar icons changing with connectivity, audio, weather and battery status](desktop/states.gif)

Use `vampiric-theme picker` to choose the **Top bar logo** and **Launcher logo** independently. Each choice persists across sessions. Try the animated Hemocortex beacon in the bar and a still Web bat in the launcher.

```sh
vampiric-theme logo bar hemocortex animated
vampiric-theme logo launcher vampiric-web still
vampiric-theme status
```

[<img src="logo/marks/hemocortex-animated.webp" alt="Hemocortex beacon" width="60">](logo/marks/hemocortex-animated.webp)
[<img src="logo/marks/vampiric-cloud-animated.webp" alt="Vampiric Cloud bat" width="60">](logo/marks/vampiric-cloud-animated.webp)
[<img src="logo/marks/vampiric-cli-animated.webp" alt="Vamp CLI vampire" width="60">](logo/marks/vampiric-cli-animated.webp)
[<img src="logo/marks/vampiric-site-animated.webp" alt="Vampiric Web brackets" width="60">](logo/marks/vampiric-site-animated.webp)

[All 15 logo names](desktop/picker.json) · [Still and animated artwork](logo/marks/)

- **Menu** — Click the top-right logo for the menu, right-click for a terminal or middle-click to switch back. The standard menu returns to its earlier position. Custom widgets stay in place.
- **[Desktop icons](desktop/README.md)** — 177 app, folder and file symbols, plus 100 status glyphs for 16 supported bar widgets. Reopen apps that cache their icons.
- **[Cursors](cursor/README.md)** — 36 shapes in nine sizes for Hyprcursor and Xcursor. A local Maplepreneur Noir installation can supply the outlines and click points.
- **[T3 Code](t3/vampiric.json)** — A dim Observatory background and matching editor, terminal and conversation colours. Switching back restores your earlier selection unless you chose a different T3 theme yourself.

The switcher skips the Obsidian, Grok, Grok Bot, browser, boot splash and remote machine helpers for that invocation. Direct `omarchy theme set` calls follow Omarchy’s own integration settings.

## Switch back or remove

| Command | Effect |
| --- | --- |
| `vampiric-theme` | Toggle Vampiric and the desktop you came from. |
| `vampiric-theme back` | Return to the saved desktop. Safe to repeat. |
| `vampiric-theme maplepreneur` | Select Maplepreneur if installed. |
| `./install --uninstall` | Return to the previous theme and remove managed integrations. Keep edited files, local history and the published T3 preset. |

To update any earlier installation, run these commands from the checkout. They also rebuild local widget copies after an Omarchy upgrade.

```sh
vampiric-theme back
git pull --ff-only
./install
```

The installer reads the existing file inventory. It stops on conflicts and keeps locally edited files. Back up any reported changes before retrying. For a failed switch, check `~/.local/state/omarchy/vampiric/transition.log`.

## Grok Bot portraits

[<img src="grok-bot/dot.gif" width="76" alt="Dot">](grok-bot/dot.gif)
[<img src="grok-bot/coach.gif" width="76" alt="Coach">](grok-bot/coach.gif)
[<img src="grok-bot/studio.gif" width="76" alt="Studio">](grok-bot/studio.gif)
[<img src="grok-bot/support.gif" width="76" alt="Support">](grok-bot/support.gif)

[Browse 13 portraits and download the ZIP](https://vampiric.tech/grok-bot/) · [File guide](grok-bot/README.md)

The portrait pack works with any desktop active. Recovery checks the SHA-256 manifest before copying to a new folder in Downloads, then verifies the copy. It leaves account settings and current avatars alone.

```sh
vampiric-theme grok-bot list
vampiric-theme grok-bot path dot gif
vampiric-theme grok-bot verify
vampiric-theme grok-bot restore
vampiric-theme grok-bot prompt
```

For a downloaded ZIP, extract it first. From the checkout, you can use the following command without installing the desktop theme. It requires Blood and a destination that does not already exist.

```sh
./bin/vampiric-theme grok-bot restore "./Recovered portraits" --from "$HOME/Downloads/grok-bot"
```

In Grok Bot, choose the profile picture, select **Upload**, choose a 256 px PNG, keep zoom at minimum and select **Set avatar**. PNG preserves the app’s activity animations. GIF plays a continuous loop. Use the SVG for editing.

## How it works

| Blood package | Responsibility |
| --- | --- |
| [runtime](runtime/) | Installation, updates, switching, menu position, T3 recovery and portrait verification |
| [desktop](desktop/) | Icon generation, widget styling, picker entries and prior settings |
| [cursor](cursor/) | Drawing, encoding, checking, applying and restoring the cursor pack |
| [Artwork workspace](motion/README.md) | Render the castle scenes, The Vault and the 13 animated portraits, then verify the exported files |
| [Integration tests](tests/) | Exercise the installed tools with isolated homes and simulated desktop services |

The theme, artwork generators and test suite use Blood. No Python installation is required. Small shell launchers build the programs and connect them to Omarchy. The bar uses Quickshell QML and its JavaScript state selectors. The installer leaves development tools in the checkout.

<details>
<summary>Run the checks or rebuild the portrait art</summary>

Run from the repository root on Omarchy. For the full suite, install `unzip`, `xmllint` (libxml2), libpng and FFmpeg with ffprobe, librsvg and animated WebP decoding. Node enables the additional bar state checks. These development dependencies are separate from the desktop installer.

```sh
(cd tests && BLOOD_NO_VERDICT_CACHE=1 blood run --offline -- check)
```

For a quicker check of installation, switching, recovery and removal, run `(cd tests && blood test --offline --engine native --timeout 180)`. The tests use disposable homes. Omarchy also provides `omarchy plugin validate "$PWD/logo"` and `omarchy agent look theme "$PWD"` for checking the plugin and previewing the desktop.

To redraw the [portraits](motion/portraits/) in a fresh folder and verify both sizes against their source, run

```sh
out=$(mktemp -d)
(cd motion/portraits && blood run --release --offline -- render "$out")
(cd motion/portraits && blood run --release --offline -- verify "$out")
```

Append one or more names, such as `dot coach`, to both commands for a smaller export. See the [wallpaper guide](motion/README.md) for the 4K renderers and source checks.

</details>

[MIT licence](LICENSE) · [Desktop credits](desktop/README.md#credits) · [Castle artwork](artwork/LICENSE) · [Vampiric HQ](https://github.com/VampiricHQ)

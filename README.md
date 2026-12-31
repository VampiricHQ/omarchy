# Vampiric for Omarchy

A moonlit desktop from the [Vampiric team](https://vampiric.tech/). Choose a scene from Vampiric Tech, [Vampiric Web](https://vampiric.dev/), [Vampiric Cloud](https://vampiric.cloud/) or [Hemocortex](https://hemocortex.com/). Switch back to your previous desktop with the same command.

![The Observatory, a moonlit telescope above a mountain lake](backgrounds/5-observatory.png)

[Twilight loop](backgrounds/loops/1-twilight.mp4) · [Midnight loop](backgrounds/loops/2-midnight.mp4) · [Nightfall loop](backgrounds/loops/3-nightfall.mp4) · [The Archive loop](backgrounds/loops/4-archive.mp4) · [The Observatory loop](backgrounds/loops/5-observatory.mp4) · [The Vault loop](backgrounds/loops/10-vault.mp4) · [Portrait versions](backgrounds/portraits/) · [All icons](desktop/README.md) · [Cursor pack](cursor/README.md)

## Install

Tested on Omarchy 4.6.1 with the Quickshell bar. Use a normal desktop account with Bash, Python 3.11+, Git, flock, gsettings and dconf. T3 Code and the Omarchy Wallpaper Engine (OWE) are optional. The theme uses your current terminal font. The T3 design prefers a locally installed Dank Mono and falls back to monospace. No fonts are bundled.

```sh
git clone https://github.com/VampiricHQ/omarchy.git
cd omarchy
./install
vampiric-theme
```

Review [install](install) and [the switcher](bin/vampiric-theme) before running them. The installer copies the palette, backgrounds, generated icons, cursor, menu plugin and two ordered hooks under your home directory. It leaves the current theme active. If your shell lacks `~/.local/bin` on its path, run `~/.local/bin/vampiric-theme`.

## Switch

Open **Vampiric Theme** in the application launcher, or choose **Appearance → Vampiric Theme** in the Omarchy menu. You can also run `vampiric-theme picker`. Choose **Top bar logo** and **Launcher logo** separately, then choose a mark and **Still** or **Animated**. Your choices persist between sessions, including when you select them before entering Vampiric.

Choose from Vampiric Tech, Vampiric Web, Vamp CLI, Vampiric Cloud and Hemocortex. The three websites have separate icons for [vampiric.dev](logo/marks/vampiric-site.svg), [vampiric.cloud](logo/marks/vampiriccloud-site.svg) and [hemocortex.com](logo/marks/hemocortex-site.svg). Seven historical marks remain available, including [Original Hemocortex](logo/marks/original-hemocortex.svg), [Tidepool](logo/marks/original-hemocortex-tidepool.svg) and [Skim](logo/marks/original-hemocortex-skim.svg). See the [logo files](logo/marks/) for the exact identifiers. To use the animated Keep mark on the bar and the still Web bat in the launcher, run

```sh
vampiric-theme logo bar hemocortex animated
vampiric-theme logo launcher vampiric-web still
```

Choose **Hemocortex → Animated** for [Beacon](logo/marks/hemocortex-animated.webp). The blood drop falls through the gate, the towers light up in sequence and the cyan star flashes. Select `original-hemocortex-skim` for the previous [Scan animation](logo/marks/original-hemocortex-skim-animated.webp) or `original-hemocortex-tidepool` for [Tidepool](logo/marks/original-hemocortex-tidepool-animated.webp). Choose **Vampiric Cloud → Animated** to see the [bat spread its wings and glide](logo/marks/vampiric-cloud-animated.webp) through the cloud. With **Vamp CLI → Animated**, a terminal prompt flashes before the [little vampire winks, bites and bounces](logo/marks/vampiric-cli-animated.webp).

The bar plays these four-second loops when Omarchy motion is on and Qt supports animated WebP. The three website icons also animate. Look for [opening brackets](logo/marks/vampiric-site-animated.webp) on vampiric.dev, a [flying bat behind a pointer](logo/marks/vampiriccloud-site-animated.webp) on vampiric.cloud and [Keep in a browser window](logo/marks/hemocortex-site-animated.webp) on hemocortex.com. The launcher uses the matching [animated SVGs](logo/marks/). Viewers without animation support show the still logo.

The [VampiricHQ profile](https://github.com/VampiricHQ) scenes are The Cathedral (Tech), Flight (Web), Terminal (CLI), Skyfall (Cloud) and Sanctum (Hemocortex).

Choose **Wallpapers** for fifteen scenes in landscape and portrait, each with **Still**, **Animated** and **Auto** modes. [Preview all fifteen scenes](motion/README.md).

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
| `vampiric-theme archive` | Choose [The Archive](backgrounds/4-archive.png), the Hemocortex wallpaper |
| `vampiric-theme hemocortex` | Alias for `vampiric-theme archive` |
| `vampiric-theme observatory` | Choose [The Observatory](backgrounds/5-observatory.png), the Vampiric Tech wallpaper |
| `vampiric-theme vampiric-tech` | Alias for `vampiric-theme observatory` |
| `vampiric-theme keep` | Hemocortex on a dark field. The earlier `skim` and `tidepool` commands still work. |
| `vampiric-theme vault loop` | Glide between the server racks of [The Vault](backgrounds/10-vault.png) |
| `vampiric-theme cathedral loop` | Watch the lights of [The Cathedral](backgrounds/11-cathedral.png) ripple across the lake |
| `vampiric-theme night-shift` | Web, CLI, Tech, Hemocortex and Cloud together |
| `vampiric-theme stargazer` | The Tech badge above the observatory |
| `vampiric-theme moonrise loop portrait` | Cloud over Nightfall on a vertical screen |
| `vampiric-theme twilight still` | Choose a still without an associated video |
| `vampiric-theme midnight loop` | Select the video directly |
| `vampiric-theme status` | Show the current scene, desktop, icons, cursor and T3 theme |

Switch to Vampiric before choosing a scene. Each scene accepts `auto`, `still` or `loop`. The default, `auto`, selects the theme PNG with a matching video available under `loops/`. Use `loop` to play the 12-second video directly or `still` for an unpaired image. OWE controls playback, including pausing while the desktop is covered. Each scene also includes a separate 2160 × 3840 portrait framing for a per-monitor renderer. A shared renderer may crop the landscape version.

Click the selected logo at the top right for the Omarchy menu, right-click for a terminal or middle-click to return. The menu returns to its original position on exit. Custom menu widgets stay in place.

![The Vault, a rose window glowing above the server racks](backgrounds/10-vault.png)

## Grok Bot portraits

[<img src="grok-bot/dot.gif" width="80" alt="Dot">](grok-bot/dot.gif) [<img src="grok-bot/coach.png" width="80" alt="Coach">](grok-bot/coach.gif) [<img src="grok-bot/studio.png" width="80" alt="Studio">](grok-bot/studio.gif) [<img src="grok-bot/support.png" width="80" alt="Support">](grok-bot/support.gif)

[Browse all 13 portraits and download the ZIP](https://vampiric.tech/grok-bot/). The [portrait pack](grok-bot/) works with any desktop theme active. Switching themes leaves profile pictures alone.

```sh
vampiric-theme grok-bot list
vampiric-theme grok-bot path dot
vampiric-theme grok-bot path dot gif
vampiric-theme grok-bot verify
vampiric-theme grok-bot restore
vampiric-theme grok-bot prompt
```

`restore` checks the SHA-256 sums and copies the pack to a fresh folder in Downloads. Pass a new folder as the last argument to choose a different destination. Use `restore --from /path/to/pack` with an unpacked backup containing `SHA256SUMS`. For recovery without installing the theme, run `./bin/vampiric-theme grok-bot restore` from the checkout. The `prompt` command prints instructions you can give an agent.

In Grok Bot, select the profile picture, choose **Upload**, pick the 256 px PNG, leave zoom at minimum and choose **Set avatar**. PNG keeps the app’s activity animations. GIF loops continuously.

To redraw the loops in a fresh folder, run the following commands from the checkout. The verifier needs `rsvg-convert`. It checks the SVG against the still and every GIF frame against the [drawing script](motion/nocturne.py) at both sizes.

```sh
out=$(mktemp -d)
uv run --with pillow==13.0.0 motion/nocturne.py "$out"
uv run --with pillow==13.0.0 motion/verify_portraits.py "$out"
```

## What changes

The dark Dracula palette uses Night for the canvas, Lilac for structure, Pink for the active action and Cyan for focus. The menu and launcher default to the Vampiric Tech badge. The landscapes use pixel art for window light, clouds and reflections.

![Animated examples of the status icons](desktop/states.gif)

- [Desktop](desktop/README.md) supplies 177 app and file symbols, status artwork and local renderers for supported bar widgets. The installer preserves their controls and leaves unsupported plugins in place. Some applications cache launcher icons until reopened.
- [Cursor](cursor/README.md) provides 36 shapes in nine sizes with animated wait states. If a compatible Maplepreneur Noir pack is already installed, the local build preserves its exact outlines and hotspots. The standalone pack has original artwork.
- [T3 Code](t3/vampiric.json) uses a dim view of The Observatory and separate editor, terminal and conversation colours. The hook uses the supported `t3 theme` commands and restores the previous selection on exit. If you choose another T3 theme by hand, it stays selected.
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

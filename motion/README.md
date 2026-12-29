# Castle wallpapers

Twilight looks across the lake. The pennant, bats and clouds move independently, and the lights from the bridge break into ripples. Midnight moves in closer to the gatehouse. Snow passes in front of the towers at two depths, with the moon behind the western ridge.

Nightfall comes from Vampiric Cloud, a product of Voxel North. Bats cross a full moon above drifting clouds. Its portrait version follows the same flight in a closer view. With Vampiric active, run `vampiric-theme nightfall loop` for the video or `vampiric-theme nightfall still` for the static image.

| Scene | Desktop | Portrait |
| --- | --- | --- |
| Twilight | [Still](../backgrounds/1-twilight.png) · [Motion](../backgrounds/loops/1-twilight.mp4) | [Still](../backgrounds/portraits/1-twilight.png) · [Motion](../backgrounds/portraits/loops/1-twilight.mp4) |
| Midnight | [Still](../backgrounds/2-midnight.png) · [Motion](../backgrounds/loops/2-midnight.mp4) | [Still](../backgrounds/portraits/2-midnight.png) · [Motion](../backgrounds/portraits/loops/2-midnight.mp4) |
| Nightfall | [Still](../backgrounds/3-nightfall.png) · [Motion](../backgrounds/loops/3-nightfall.mp4) | [Still](../backgrounds/portraits/3-nightfall.png) · [Motion](../backgrounds/portraits/loops/3-nightfall.mp4) |

![The castle, the reflection of bridge lanterns on the lake and bats against a pink sky](../backgrounds/1-twilight.png)

![The same castle above a valley in moonlight](../backgrounds/2-midnight.png)

## Playback

The PNGs belong in the Omarchy picker. Each has a matching video of the same name under `loops/` for the Omarchy Wallpaper Engine (OWE). The separately framed portrait files are available for a vertical screen, a per-output player or a vertical stream. A shared wallpaper renderer may crop the desktop version on a rotated monitor.

All six videos run for 12 seconds at 24 fps without sound. The landscape files are 3840 × 2160 and the portrait files are 2160 × 3840. They use H.264, 8-bit 4:2:0 and Rec. 709. The first frame of each loop is the source of its still. Frame 288 begins the next cycle and is intentionally omitted from the video.

## Rebuild and check

The local renderer builds Twilight and Midnight from layers. Nightfall ships as finished artwork with the Voxel North credit. Run these from the repository root with [uv](https://docs.astral.sh/uv/), FFmpeg with libx264 and ffprobe. Python dependencies are declared in each script. The example writes to a temporary folder and leaves the installed artwork intact.

```sh
out=$(mktemp -d)
uv run motion/render.py --output "$out"
uv run motion/verify.py "$out"
```

To check all six shipped videos, run `uv run motion/verify.py`. It compares the opening frame of each video to its still, decodes every frame, checks colour and encoding metadata, and compares the loop seam with ordinary frame changes. It also checks Twilight and Midnight against their source frames. To explore the scene, use `--stills` or `--only 2-midnight` with the renderer. Omitting `--output` replaces the matching files in [backgrounds](../backgrounds/).

## Artwork

The [nine editable layers](../artwork/) come from the [Vampiric Web castle illustration](https://github.com/maplepreneur/vampiric-web/blob/b06730eb9a792342bcc626e86e5a0973c1188a0a/site/art/castle.png) and its [source](https://github.com/maplepreneur/vampiric-web/blob/b06730eb9a792342bcc626e86e5a0973c1188a0a/site/art/castle.py). The source groups the island, bridge, windows and shoreline together. The original website shading is omitted to leave room for a wider sky and a different crop on each screen. The renderer uses these layers locally and requires no remote artwork or font files.

© 2026 Maplepreneur and Vampiric Web contributors. [MIT licence](../artwork/LICENSE).

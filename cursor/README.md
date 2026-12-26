# Vampiric cursors

![The standalone set of 36 Vampiric cursor shapes on Night and Paper](preview.png)

The pointer has a pearl tip, a folded lilac face and a pink seam. **Wait** and **Progress** each cycle through 12 frames at 84 ms per frame. The pack supports Hyprcursor and Xcursor with 190 names, including aliases, at 24, 32, 36, 40, 48, 60, 64, 72 and 96 px.

## Installation

The main theme installer handles this pack. For a separate install, run these from the repository root as your desktop user.

```sh
cursor/install
cursor/manage on
cursor/manage off
```

- `install` builds the pack with Python 3 and places it in `~/.local/share/icons/Vampiric-Cursors`. A symlink under `~/.icons` supports older clients. An existing different pack or link stops the install.
- `on` records the previous desktop cursor settings, keeps the current size and selects the new cursors. `off` restores settings still managed by Vampiric. Both can run repeatedly. Applications that cache cursors may need reopening.
- For theme hooks, run `off` before other themes activate and `on` after they release their settings. The [UWSM snippet](env.sh) applies only on a Vampiric login. Moving that snippet out of the UWSM environment directory disables its login behaviour.

## Artwork and local fit

The [standalone artwork](art.py) and generator are supplied under the [repository licence](../LICENSE). [Vimix](https://github.com/vinceliuice/Vimix-cursors) inspired the slim, folded shape. All artwork in the preview is drawn from the included source.

If [Maplepreneur Noir](https://github.com/maplepreneur/maplepreneur/tree/main/omarchy/cursors) is already installed, the installer reads its Xcursor files locally and adapts the colours. This preserves the exact outlines, click points and animation timing. Pass `cursor/install --standalone` on a fresh install to choose the illustrated version instead. Noir artwork belongs to © 2026 Maplepreneur™ and stays outside this repository. Keep local Noir adaptations private unless you have permission to redistribute them.

## Verification

Run `python3 cursor/test.py` for a disposable install, format checks, mocked desktop switching, startup and restoration tests. The [shape table](shapes.txt) lists the click points and API names shared by both formats.

To rebuild the gallery from the standalone set, run the following with Pycairo and a local copy of Dank Mono. The font software is excluded.

```sh
scratch=$(mktemp -d)
HOME="$scratch" cursor/install --standalone
python3 cursor/preview.py "$scratch/.local/share/icons/Vampiric-Cursors" "$scratch/preview.png"
```

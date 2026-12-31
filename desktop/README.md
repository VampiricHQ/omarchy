# Vampiric desktop icons

![A row of changing connection, audio, microphone, weather, agent and battery states](states.gif)

The loop demonstrates example state changes. Live icons follow the machine. Bluetooth pulses during discovery and the little bat signals a low agent quota. At rest the bar stays still.

![A selection of launcher crests and all 100 bar states](preview.png)

## What changes

- The launcher, dock and file manager use 177 app, folder and file symbols. **Vampiric Theme → Launcher logo** changes the Vampiric, Omarchy and T3 Code icons together. The top bar has its own choice. The Web icon keeps its winged V. Most other symbols sit in a lilac crest with the pink drop.
- The [alias map](aliases.json) has 569 launcher names and 1,400 freedesktop names. Local RubyMine Toolbox names are discovered during installation. Grok Bot and Obsidian stay outside both sets.
- The bar can style 16 Omarchy widgets. It keeps each widget’s ID, position, controls, shortcuts, labels and settings. Matching standalone workspace, network, monitor and agent clones inherit the same treatment. Existing custom sources and service plugins such as Windscribe keep their own controls.
- Applications can cache their icons until reopened. The desktop pack has no font dependency.

## Installation and recovery

Use the repository installer for the full theme. Its hooks call [manage](manage), which runs the [Blood desktop program](main.blood) compiled at installation. The installed commands work without a compiler. Installation prepares three user directories.

| Directory | Contents |
| --- | --- |
| `~/.config/omarchy/icons/vampiric` | Omarchy SVG aliases |
| `~/.local/share/icons/Vampiric` | GTK and Qt SVG aliases, under XDG_DATA_HOME when configured |
| `~/.local/state/omarchy/vampiric-desktop` | Private, locally rendered bar sources, lookup table and prior choices |

The renderer builds on the locally installed Quickshell widgets. It leaves the system plugins in place. An unsupported widget keeps its current appearance. Reinstall after an Omarchy upgrade to rebuild those copies. Keep the generated state directory private. It can contain details from local plugins.

To recover the prior bar sources and icon choices while keeping the palette, run `~/.local/share/omarchy-vampiric/desktop/manage off`. Use `on` while Vampiric is active to reapply. Restore changes only settings still owned by the theme. The installer reports modified or unmanaged files before replacing a directory.

## Verification and artwork

From the repository root, run the [lifecycle test](desktop_tests.blood) with Blood 0.0.28, the Omarchy 4.6.1 widgets and `xmllint` (libxml2). It builds the program offline and exercises install, selection, menu changes and recovery in a temporary home with simulated preferences. If Node is available it also checks the [state selectors](State.js) against 1,110 inputs.

```bash
(cd desktop && blood test --offline)
```

The [SVG paths](glyphs.json) use a 24-unit drawing grid. Edit them to change both the installed artwork and the [guide illustrations](preview.blood). Regenerate the still with librsvg and the four-second loop with librsvg and ImageMagick.

```bash
desktop/manage preview | rsvg-convert -o desktop/preview.png
desktop/manage states "$PWD/desktop/states.gif"
```

## Credits

The [Vampiric Web identity](https://github.com/VampiricHQ/vampiric.dev/tree/main/brand) supplies the V, fangs and drop. The status logic, test cases and launcher aliases adapt [Maplepreneur’s Omarchy integration](https://github.com/maplepreneur/maplepreneur/tree/main/omarchy). These are new vector illustrations. Third-party names and marks belong to their respective owners.

The bar builds on [Omarchy](https://github.com/omacom/omarchy) under its [MIT licence](LICENSE-Omarchy) and supports the monitor widget by coricogit under its [MIT licence](LICENSE-Monitor).

# One-click launcher for a set of feeds (Linux)

The standard desktop entry (see [Install](../README.md#install)) plays whatever is listed under `[feeds]` in `multiview.ini`. If you watch the same few feeds often, you can give each set its own icon in the app launcher and pin it to your dock or taskbar.

These steps were tested on Pop!_OS 24.04 (COSMIC). They also work on GNOME, KDE and other desktops that follow the freedesktop.org standards; only the pinning step differs.

## Placeholders

Replace these everywhere they appear below:

| Placeholder | Meaning | Example |
| --- | --- | --- |
| `<MULTIVIEW_DIR>` | Full path to your `multiview` folder | `/home/alice/multiview` |
| `<PRESET_ID>` | Short file name, no spaces | `morning-news` |
| `<PRESET_NAME>` | Name shown in the app launcher | `Morning News` |
| `<FEED_1>`, `<FEED_2>`, … | The feed URLs (up to four) | `https://example.com/stream-a` |

## 1. Write a script that starts the feeds

Create `<MULTIVIEW_DIR>/<PRESET_ID>.sh`:

```bash
#!/bin/bash
# <PRESET_NAME>
cd "$(dirname "$0")"
./multiview.py '<FEED_1>' '<FEED_2>'
```

Make it executable and test it from a terminal:

```bash
chmod +x <MULTIVIEW_DIR>/<PRESET_ID>.sh
<MULTIVIEW_DIR>/<PRESET_ID>.sh
```

The `#!/bin/bash` first line is required. A terminal runs a script without it, but the desktop refuses to and clicking the icon silently does nothing (the log shows `Exec format error`).

The `cd` line lets the script find `./multiview.py` however it is started.

## 2. Add an icon

Any SVG or PNG works. This repo includes a generic one, [`preset-launcher-icon.svg`](preset-launcher-icon.svg) (a screen with two feeds side by side). Install it under the name `<PRESET_ID>`:

```bash
mkdir -p ~/.local/share/icons/hicolor/scalable/apps
cp <MULTIVIEW_DIR>/docs/preset-launcher-icon.svg ~/.local/share/icons/hicolor/scalable/apps/<PRESET_ID>.svg
```

For a PNG, use `~/.local/share/icons/hicolor/256x256/apps/<PRESET_ID>.png` instead.

## 3. Create the launcher

Create `~/.local/share/applications/<PRESET_ID>.desktop`:

```ini
[Desktop Entry]
Type=Application
Name=<PRESET_NAME>
Comment=Open <PRESET_NAME> in multiview
Exec=/bin/bash <MULTIVIEW_DIR>/<PRESET_ID>.sh
Path=<MULTIVIEW_DIR>
Icon=<PRESET_ID>
Terminal=false
Categories=AudioVideo;Video;Player;
StartupWMClass=multiview
```

Paths in a `.desktop` file must be absolute: `~` and `$HOME` are not expanded. `Exec=/bin/bash …` runs the script even if its `#!/bin/bash` line is missing.

Check the file and refresh the launcher's caches:

```bash
desktop-file-validate ~/.local/share/applications/<PRESET_ID>.desktop
update-desktop-database ~/.local/share/applications 2>/dev/null
gtk-update-icon-cache -f -t ~/.local/share/icons/hicolor 2>/dev/null
```

`desktop-file-validate` prints nothing when the file is fine.

## 4. Pin it

1. Open the app library and search for `<PRESET_NAME>`. If it is not listed yet, log out and back in.
2. Click it once to check that multiview opens with your feeds.
3. Right-click it and choose **Pin to dock** (COSMIC). On GNOME it is **Pin to Dash**; on KDE, **Pin to Task Manager**.

`StartupWMClass=multiview` groups the running window with the other multiview launchers, so the open window may appear under a different multiview icon in the dock. Remove that line if you would rather have each preset show separately.

## Troubleshooting

If clicking the icon does nothing, check the log right after clicking:

```bash
journalctl --user --since "-5min" | grep -i <PRESET_ID>
```

| Message | Fix |
| --- | --- |
| `Exec format error` | Add `#!/bin/bash` as the script's first line, or start `Exec=` with `/bin/bash` |
| `No such file or directory` | A path in `Exec=` or `Path=` is wrong or not absolute |
| `Permission denied` | Run `chmod +x` on the script |

No message at all usually means the launcher was not found: run the `update-desktop-database` step again, or log out and back in.

## Removing it

```bash
rm ~/.local/share/applications/<PRESET_ID>.desktop
rm ~/.local/share/icons/hicolor/scalable/apps/<PRESET_ID>.svg
```

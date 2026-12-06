# One-click launcher for a set of feeds (Linux)

The standard desktop entry (see [Install](../README.md#install)) plays whatever is listed under `[feeds]` in `multiview.ini`. If you watch the same few feeds often, you can give each set its own icon in the app launcher and pin it to your dock or taskbar.

A preset launched this way behaves like its own app:

- System monitors list it under the preset's name, with all of multiview's processes (sandbox, browser engine) counted together, instead of under "Python".
- The dock shows the open window under the preset's icon.
- Quitting it from the system monitor or the dock closes the whole viewer, sandbox included.

These steps were tested on Pop!_OS 24.04 (COSMIC). They also work on GNOME, KDE and other desktops that follow the freedesktop.org standards; only the pinning step differs, and how each system monitor groups processes into apps.

## Placeholders

Replace these everywhere they appear below:

| Placeholder | Meaning | Example |
| --- | --- | --- |
| `<MULTIVIEW_DIR>` | Full path to your `multiview` folder | `/home/alice/multiview` |
| `<PRESET_ID>` | Short name: letters, digits, `.`, `_` or `-`, no spaces | `morning-news` |
| `<PRESET_NAME>` | Name shown in the app launcher | `Morning News` |
| `<FEED_1>`, `<FEED_2>`, … | The feed URLs (up to four) | `https://example.com/stream-a` |

## 1. Give the preset its own name for Python

Create a link to `python3` named after the preset, inside the `multiview` folder:

```bash
ln -s /usr/bin/python3 <MULTIVIEW_DIR>/<PRESET_ID>
```

Then check that the preset starts from a terminal:

```bash
<MULTIVIEW_DIR>/<PRESET_ID> <MULTIVIEW_DIR>/multiview-preset.py '<FEED_1>' '<FEED_2>'
```

[`multiview-preset.py`](../multiview-preset.py) runs multiview through that link and stays running as the parent of the whole viewer. Close the window, or press Ctrl+C in the terminal, to stop it.

Why a link: system monitors such as COSMIC's give a process the name of the desktop entry whose `Exec=` program matches the process's command (`argv[0]`) or executable. Started as plain `python3`, multiview is listed as "Python"; started through `<PRESET_ID>`, it is listed as the preset. The link has to be inside the `multiview` folder, because the sandbox can only see that folder and `/usr`.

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
Exec=<MULTIVIEW_DIR>/<PRESET_ID> <MULTIVIEW_DIR>/multiview-preset.py <FEED_1> <FEED_2>
Path=<MULTIVIEW_DIR>
Icon=<PRESET_ID>
Terminal=false
Categories=AudioVideo;Video;Player;
StartupWMClass=<PRESET_ID>
```

- The file name, the link from step 1 and `StartupWMClass` must all be `<PRESET_ID>`: multiview-preset.py sets the window's app ID to the link's name, and the dock matches that against the desktop entry.
- `Exec=` must start with the link, not with `python3` or `/bin/bash`. A launcher whose `Exec=` starts with `/bin/bash` makes some system monitors list every bash process on the system (terminals included) under the preset's name.
- Paths in a `.desktop` file must be absolute: `~` and `$HOME` are not expanded.
- A feed URL containing spaces, quotes, `%`, `$`, `` ` `` or `\` needs quoting by the [desktop entry rules](https://specifications.freedesktop.org/desktop-entry-spec/latest/exec-variables.html). Ordinary `https://` links don't.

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

Docks and system monitors may read desktop entries only when they start. After creating or changing one, if the dock opens an old version or the system monitor doesn't list the preset, log out and back in (or close and reopen the system monitor).

## Stopping it

- **System monitor:** select `<PRESET_NAME>` under Applications and choose Quit (or Force Quit). On monitors that list processes only, end the process named `<PRESET_ID>`.
- **Dock:** close the window as usual.

Either way the sandbox and the browser engine close too. multiview-preset.py passes the request on to the whole viewer and forces it after 5 seconds; if multiview-preset.py itself is force-killed, the viewer is still told to quit.

## Troubleshooting

If clicking the icon does nothing, check the log right after clicking:

```bash
journalctl --user --since "-5min" | grep -iE '<PRESET_ID>|multiview'
```

| Message | Fix |
| --- | --- |
| `No such file or directory` | A path in `Exec=` or `Path=` is wrong or not absolute, or the link from step 1 is missing |
| `Permission denied` | The link must point to `python3`: `ls -l <MULTIVIEW_DIR>/<PRESET_ID>` |

No message at all usually means the launcher was not found: run the `update-desktop-database` step again, or log out and back in.

If it plays but the system monitor lists it as "Python", the desktop entry's `Exec=` doesn't start with the link, or the system monitor was already open before the entry changed: reopen it.

## Removing it

```bash
rm ~/.local/share/applications/<PRESET_ID>.desktop
rm ~/.local/share/icons/hicolor/scalable/apps/<PRESET_ID>.svg
rm <MULTIVIEW_DIR>/<PRESET_ID>
```

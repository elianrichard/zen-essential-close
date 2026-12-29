# Essentials Close Dash

A mod for [Zen Browser](https://zen-browser.app) that stops you from deleting Essentials by accident.
Hover an open Essential and you get a dash that closes (unloads) it, never an X.

![An open Essential showing the dash in its top-left corner](mod/image.png)

## Behavior

| Action | Result |
| --- | --- |
| Hover an open Essential | Dash appears top-left, no X |
| Click the dash | The tab unloads and the Essential stays |
| Hover a closed Essential | No button |
| Click a closed Essential | It reopens |
| Right-click > Remove from Essentials | The only menu action that removes it |

Regular and pinned tabs are unchanged.

The dash follows the `zen.pinned-tab-manager.close-shortcut-behavior` preference in `about:config`:

- `reset-unload-switch` (default): reopens at the saved URL.
- `unload-switch`: keeps the current page.
- Any other value hides the dash.

## Install

**With [Sine](https://github.com/CosmoCreeper/Sine):** in Settings > Sine Mods, install from
`elianrichard/zen-essential-close/tree/main/mod`. This route has not been tested yet.

**Without Sine:** clone this repository, then run the installer with your profile folder
(listed as "Root Directory" in `about:profiles`). It backs up `zen-themes.json` first.

```bash
python3 install.py "<profile folder>"
```

In Zen, open Settings > Zen Mods and switch the mod off and on.

To uninstall, remove the mod on the page where you installed it.

## Limits

- Double-clicking the dash closes and immediately reopens the tab. The Essential is kept.
- Dragging an Essential out of the grid still removes it from Essentials.
- Split-view Essentials and Essentials playing audio are untested.

## Development

```
mod/          the mod itself (what Sine installs)
install.py    installer for Zen's built-in mod loader
test/         end-to-end check
```

`python3 test/verify.py` runs the mod in a headless Zen with a throwaway profile and does not
touch your own. It is written for macOS with Zen in `/Applications`, tested on Zen 1.27.1b.

## License

[MIT](LICENSE)

# Essentials close dash

Local Zen Mod (tested on Zen 1.27.1b).

- Essentials never show an X.
- Hover an open Essential: a dash appears top-left. Click it to unload the tab. The Essential stays.
- A closed Essential shows no button.
- To remove an Essential: right-click > Remove from Essentials.

The dash follows `zen.pinned-tab-manager.close-shortcut-behavior`: `reset-unload-switch`
(default) reopens at the saved URL, `unload-switch` keeps the current page. With any other
value the dash is hidden.

Limits:
- Double-clicking the dash closes and immediately reopens the tab. The Essential is kept.
- Dragging an Essential out of the grid still removes it.
- Not tested: split-view Essentials, Essentials playing audio.

Test (headless Zen, throwaway profile): `python3 test/verify.py`

Install, either way:
- **Sine:** add this mod from its GitHub repository. Not yet tested with Sine.
- **Without Sine:** download the repository and run `python3 install.py "<profile folder>"` from its root
  (folder path is in `about:profiles`), then switch the mod off and on in Settings > Zen Mods.

Uninstall: remove the mod on the page where you installed it.

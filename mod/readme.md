# Essentials Close Dash

Stops you from deleting Essentials by accident.

- Essentials never show an X.
- Hover an open Essential: a dash appears top-left. Click it to unload the tab. The Essential stays.
- A closed Essential shows no button.
- To remove an Essential: right-click > Remove from Essentials.

The dash follows `zen.pinned-tab-manager.close-shortcut-behavior`: `reset-unload-switch`
(default) reopens at the saved URL, `unload-switch` keeps the current page. Any other value
hides the dash.

Limits: double-clicking the dash reopens the tab, and dragging an Essential out of the grid
still removes it.

Source and full docs: https://github.com/elianrichard/zen-essential-close

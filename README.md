<div align="center">

<img src="https://i.imgur.com/p3MQExE.png" alt="Clipnux Logo" width="600"/>

# Clipnux

Clipboard history for Ubuntu that feels native. Open it anywhere, search your recent copies, paste with a click, and tune it to your workflow.

</div>

---

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)
![Status](https://img.shields.io/badge/status-active-brightgreen)
![Installs](https://img.shields.io/badge/installs-1%2B-blue)

[![Discord](https://img.shields.io/badge/Discord-join%20us-7289DA?style=flat&logo=discord)](https://discord.gg/wicks)
[![Instagram](https://img.shields.io/badge/Instagram-%40wicknux-E4405F?style=flat&logo=instagram)](https://www.instagram.com/wicknux/)

Clipnux runs a tiny background watcher that stores what you copy, and a fast popup (like Win+V) you can open from any app. It works on both Wayland and Xorg.

## Highlights

- Searchable clipboard history (text)
- Paste or copy with a single click or Enter
- Keyboard friendly: Up/Down to navigate, Enter to act
- Per-item actions: Copy, Paste, Delete
- Clear all history
- Settings in-app:
  - Shortcut (GNOME custom keybinding)
  - Max history size
  - Click-to-copy vs click-to-paste
  - Auto-close after Copy/Paste
- Wayland and Xorg support

## Requirements

- Ubuntu 22.04+ (tested on 24.04)
- Python 3.10+
- Desktop: GNOME (for global shortcut)

System tools Clipnux can use:
- Wayland: `wl-clipboard` (wl-copy) and `wtype` for type-to-paste
- Xorg: `xclip` for clipboard, `xdotool` for type-to-paste

## Quick install

```bash
# Clone
git clone https://github.com/wickstudio/clipnux.git ~/Desktop/clipboard
cd ~/Desktop/clipboard

# Install (creates venv, installs system deps, sets shortcut)
chmod +x install.sh
./install.sh
```

After install, press Super+Alt+V to open Clipnux.

## Usage

- Open: Super+Alt+V (configurable in Settings)
- Search: type in the search box
- Actions per item:
  - Copy: copies to clipboard
  - Paste: types into the current app (wtype/xdotool)
  - Delete: removes from history
- Double-click row or press Enter on a selected row to act based on your setting:
  - Click-to-copy ON: copies (optionally closes)
  - Click-to-copy OFF: pastes (optionally closes)

## Settings

Open Settings in the popup:
- Shortcut: set to something like `<Super><Alt>v` or `<Super><Alt>space`, then click "Apply Shortcut"
- Max history: cap the number of saved items
- Click-to-copy: toggle copy vs paste on row activation
- Close after Copy/Paste: auto-close behavior

Settings live at:
- Config: `~/.config/clipnux/config.json`
- History: `~/.local/share/clipnux/history.json`

## Services

Clipnux installs a user service that watches the clipboard:

```bash
systemctl --user status clipnux-watcher.service | cat
systemctl --user restart clipnux-watcher.service
systemctl --user disable --now clipnux-watcher.service
```

## Uninstall

```bash
systemctl --user disable --now clipnux-watcher.service
rm -f ~/.local/bin/clipnux
rm -f ~/.config/systemd/user/clipnux-watcher.service
rm -rf ~/.config/clipnux ~/.local/share/clipnux

# Remove GNOME shortcut entry
SCHEMA=org.gnome.settings-daemon.plugins.media-keys
BASE="/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings"
ENTRY="$BASE/clipnux/"
current=$(gsettings get $SCHEMA custom-keybindings)
if echo "$current" | grep -q "$ENTRY"; then
  gsettings set $SCHEMA custom-keybindings "$(echo "$current" | sed "s, '$ENTRY',," | sed "s,\['\],@as [],")"
fi
```

## FAQ

- Why do I need wtype/xdotool? They let Clipnux "type" the text into the current app for true paste-anywhere.
- Wayland vs Xorg?
  - Wayland: uses `wl-copy` and `wtype` if available
  - Xorg: uses `xclip` and `xdotool`
- Does it handle images or rich text?
  - Not yet. Clipnux focuses on plain text speed and simplicity.

## Support & Community

- **Discord**: [Join our server](https://discord.gg/wicks) for help, updates, and chat
- **Instagram**: Follow [@wicknux](https://www.instagram.com/wicknux/) for project updates

## Contributing

Issues and PRs welcome. If you have ideas for themes, image support, or sync, open a discussion.

## License

MIT © wickstudio
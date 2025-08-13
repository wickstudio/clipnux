#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$HOME/Desktop/clipboard"
VENV_DIR="$PROJECT_DIR/.venv"
PYBIN="$VENV_DIR/bin/python"
LAUNCHER="$HOME/.local/bin/clipnux"
SERVICE_FILE="$HOME/.config/systemd/user/clipnux-watcher.service"

sudo apt update
sudo apt install -y python3-venv python3-pip xclip wl-clipboard xdotool wtype gir1.2-gtk-3.0 libgtk-3-dev libcairo2-dev pkg-config python3-gi python3-gi-cairo gsettings-desktop-schemas

cd "$PROJECT_DIR"
python3 -m venv --system-site-packages "$VENV_DIR"
source "$VENV_DIR/bin/activate"
pip install -r requirements.txt

echo "Creating Clipnux launcher at $LAUNCHER"
mkdir -p "$HOME/.local/bin"
cat > "$LAUNCHER" << 'EOF'
#!/usr/bin/env bash
source "$HOME/Desktop/clipboard/.venv/bin/activate"
python "$HOME/Desktop/clipboard/src/launcher.py"
EOF
chmod +x "$LAUNCHER"

mkdir -p "$HOME/.config/systemd/user"
cat > "$SERVICE_FILE" << EOF
[Unit]
Description=Clipnux Watcher
After=graphical-session.target

[Service]
Type=simple
ExecStart=%h/Desktop/clipboard/.venv/bin/python %h/Desktop/clipboard/src/watcher.py
Restart=always
RestartSec=1

[Install]
WantedBy=default.target
EOF

systemctl --user daemon-reload
systemctl --user enable --now clipnux-watcher.service

if command -v gsettings >/dev/null 2>&1; then
	SCHEMA=org.gnome.settings-daemon.plugins.media-keys
	BASE='/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings'
	ENTRY="$BASE/clipnux/"
	existing=$(gsettings get $SCHEMA custom-keybindings)
	if [[ "$existing" != *"$ENTRY"* ]]; then
		if [[ "$existing" == "@as []" || "$existing" == "[]" ]]; then
			gsettings set $SCHEMA custom-keybindings "['$ENTRY']"
		else
			trimmed=${existing%]}
			gsettings set $SCHEMA custom-keybindings "$trimmed, '$ENTRY']"
		fi
	fi
	gsettings set $SCHEMA.custom-keybinding:$ENTRY name 'Clipnux'
	gsettings set $SCHEMA.custom-keybinding:$ENTRY command "$LAUNCHER"
	gsettings set $SCHEMA.custom-keybinding:$ENTRY binding '<Super><Alt>v'
fi

echo "Clipnux installed. Press Super+Alt+V to open." 
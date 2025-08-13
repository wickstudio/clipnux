#!/usr/bin/env python3
import json
import os
from pathlib import Path
from typing import Dict, Any
import subprocess

CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "clipnux"
CONFIG_FILE = CONFIG_DIR / "config.json"

_DEFAULT_CONFIG: Dict[str, Any] = {
	"max_items": 50,
	"keybinding": "<Super><Alt>v",
	"click_to_copy": True,
	"close_on_copy": False,
	"close_on_paste": True,
}

_GSETTINGS_SCHEMA = "org.gnome.settings-daemon.plugins.media-keys"
_GSETTINGS_BASE = "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings"
_GSETTINGS_ENTRY = f"{_GSETTINGS_BASE}/clipnux/"


def _ensure_dir() -> None:
	CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def load_config() -> Dict[str, Any]:
	_ensure_dir()
	if not CONFIG_FILE.exists():
		return dict(_DEFAULT_CONFIG)
	try:
		with open(CONFIG_FILE, "r", encoding="utf-8") as f:
			data = json.load(f)
			if isinstance(data, dict):
				cfg = dict(_DEFAULT_CONFIG)
				cfg.update({k: v for k, v in data.items() if k in _DEFAULT_CONFIG})
				return cfg
			return dict(_DEFAULT_CONFIG)
	except Exception:
		return dict(_DEFAULT_CONFIG)


def save_config(cfg: Dict[str, Any]) -> None:
	_ensure_dir()
	tmp = CONFIG_FILE.with_suffix(".json.tmp")
	with open(tmp, "w", encoding="utf-8") as f:
		json.dump(cfg, f, ensure_ascii=False, indent=2)
	os.replace(tmp, CONFIG_FILE)


def get_max_items() -> int:
	cfg = load_config()
	try:
		v = int(cfg.get("max_items", _DEFAULT_CONFIG["max_items"]))
		return v if v > 0 else _DEFAULT_CONFIG["max_items"]
	except Exception:
		return _DEFAULT_CONFIG["max_items"]


def set_max_items(value: int) -> None:
	cfg = load_config()
	cfg["max_items"] = max(1, int(value))
	save_config(cfg)


def get_keybinding() -> str:
	cfg = load_config()
	kb = cfg.get("keybinding", _DEFAULT_CONFIG["keybinding"])
	return str(kb)


def set_keybinding(binding: str) -> None:
	cfg = load_config()
	cfg["keybinding"] = str(binding)
	save_config(cfg)


def get_click_to_copy() -> bool:
	return bool(load_config().get("click_to_copy", _DEFAULT_CONFIG["click_to_copy"]))


def set_click_to_copy(enabled: bool) -> None:
	cfg = load_config()
	cfg["click_to_copy"] = bool(enabled)
	save_config(cfg)


def get_close_on_copy() -> bool:
	return bool(load_config().get("close_on_copy", _DEFAULT_CONFIG["close_on_copy"]))


def set_close_on_copy(enabled: bool) -> None:
	cfg = load_config()
	cfg["close_on_copy"] = bool(enabled)
	save_config(cfg)


def get_close_on_paste() -> bool:
	return bool(load_config().get("close_on_paste", _DEFAULT_CONFIG["close_on_paste"]))


def set_close_on_paste(enabled: bool) -> None:
	cfg = load_config()
	cfg["close_on_paste"] = bool(enabled)
	save_config(cfg)


def _gsettings_get(key: str) -> str:
	try:
		out = subprocess.check_output(["gsettings", "get", _GSETTINGS_SCHEMA, key], text=True)
		return out.strip()
	except Exception:
		return "@as []"


def _gsettings_set(key: str, value: str) -> None:
	try:
		subprocess.run(["gsettings", "set", _GSETTINGS_SCHEMA, key, value], check=False)
	except Exception:
		pass


def apply_gsettings_keybinding(binding: str) -> None:
	try:
		current = _gsettings_get("custom-keybindings")
		entry = _GSETTINGS_ENTRY
		if entry not in current:
			if current == "@as []" or current == "[]":
				new_list = f"['{entry}']"
			else:
				trimmed = current[:-1] if current.endswith("]") else current
				new_list = f"{trimmed}, '{entry}']" if not trimmed.endswith(",") else f"{trimmed} '{entry}']"
			_gsettings_set("custom-keybindings", new_list)
		subprocess.run(["gsettings", "set", f"{_GSETTINGS_SCHEMA}.custom-keybinding:{entry}", "name", "Clipnux"], check=False)
		subprocess.run(["gsettings", "set", f"{_GSETTINGS_SCHEMA}.custom-keybinding:{entry}", "command", str(Path.home() / ".local/bin/clipnux")], check=False)
		subprocess.run(["gsettings", "set", f"{_GSETTINGS_SCHEMA}.custom-keybinding:{entry}", "binding", binding], check=False)
	except Exception:
		pass 
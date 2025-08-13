#!/usr/bin/env python3
import json
import os
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime, timezone
from config import get_max_items

HISTORY_DIR = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "clipnux"
HISTORY_FILE = HISTORY_DIR / "history.json"


def _ensure_dirs() -> None:
	HISTORY_DIR.mkdir(parents=True, exist_ok=True)


def _read_json() -> List[Dict[str, Any]]:
	if not HISTORY_FILE.exists():
		return []
	try:
		with open(HISTORY_FILE, "r", encoding="utf-8") as f:
			data = json.load(f)
			if isinstance(data, list):
				return data
			return []
	except Exception:
		return []


def _write_json(items: List[Dict[str, Any]]) -> None:
	tmp = HISTORY_FILE.with_suffix(".json.tmp")
	with open(tmp, "w", encoding="utf-8") as f:
		json.dump(items, f, ensure_ascii=False, indent=2)
	os.replace(tmp, HISTORY_FILE)


def _now_iso() -> str:
	return datetime.now(timezone.utc).isoformat()


def normalize_text(text: str) -> str:
	if text is None:
		return ""
	normalized = text.replace("\r\n", "\n").replace("\r", "\n").strip()
	if len(normalized) > 10000:
		normalized = normalized[:10000]
	return normalized


def add_item(text: str) -> None:
	if not text:
		return
	text = normalize_text(text)
	if not text:
		return
	_ensure_dirs()
	items = _read_json()
	items = [item for item in items if item.get("text") != text]
	items.insert(0, {"text": text, "timestamp": _now_iso(), "type": "text"})
	max_items = get_max_items()
	if len(items) > max_items:
		items = items[:max_items]
	_write_json(items)


def get_items() -> List[Dict[str, Any]]:
	_ensure_dirs()
	items = _read_json()
	max_items = get_max_items()
	if len(items) > max_items:
		items = items[:max_items]
		_write_json(items)
	return items


def clear_history() -> None:
	_ensure_dirs()
	_write_json([])


def delete_item(index: int) -> None:
	items = _read_json()
	if 0 <= index < len(items):
		del items[index]
		_write_json(items)


def delete_first_with_text(text: str) -> None:
	if not text:
		return
	items = _read_json()
	for i, item in enumerate(items):
		if item.get("text") == text:
			del items[i]
			_write_json(items)
			return 
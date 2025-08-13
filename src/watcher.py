#!/usr/bin/env python3
import subprocess
import time
import sys
import os
import shutil
from typing import Optional
from history import add_item, normalize_text


def _has_cmd(cmd: str) -> bool:
	return shutil.which(cmd) is not None


def read_clipboard() -> Optional[str]:
	if os.environ.get("WAYLAND_DISPLAY") and _has_cmd("wl-paste"):
		try:
			result = subprocess.run(["wl-paste", "-n"], capture_output=True, text=True, timeout=0.7)
			if result.returncode == 0:
				return result.stdout
		except Exception:
			pass
	try:
		result = subprocess.run(["xclip", "-selection", "clipboard", "-o"], capture_output=True, text=True, timeout=0.7)
		if result.returncode == 0:
			return result.stdout
	except Exception:
		pass
	return None


def main() -> int:
	last_text: Optional[str] = None
	while True:
		text = read_clipboard()
		if text is not None:
			text = normalize_text(text)
			if text and text != last_text:
				add_item(text)
				last_text = text
		time.sleep(0.5)
	return 0


if __name__ == "__main__":
	sys.exit(main()) 
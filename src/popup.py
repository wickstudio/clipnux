#!/usr/bin/env python3
import gi
import subprocess
import sys
import os
import shutil
from typing import List, Dict
from history import get_items, clear_history, delete_first_with_text
from config import (
	get_max_items, set_max_items,
	get_keybinding, set_keybinding, apply_gsettings_keybinding,
	get_click_to_copy, set_click_to_copy,
	get_close_on_copy, set_close_on_copy,
	get_close_on_paste, set_close_on_paste,
)

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib


def _has_cmd(cmd: str) -> bool:
	return shutil.which(cmd) is not None


def _run(cmd: List[str], input_text: str = None) -> None:
	try:
		subprocess.run(cmd, input=input_text, text=True, timeout=0.8)
	except Exception:
		pass


class SettingsDialog(Gtk.Dialog):
	def __init__(self, parent: Gtk.Window) -> None:
		super().__init__(title="Settings", transient_for=parent, flags=0)
		self.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL, Gtk.STOCK_SAVE, Gtk.ResponseType.OK)
		box = self.get_content_area()
		box.set_border_width(8)
		grid = Gtk.Grid(column_spacing=12, row_spacing=10)
		box.add(grid)

		lbl_max = Gtk.Label(label="Max history items:")
		lbl_max.set_xalign(0)
		adj = Gtk.Adjustment(value=get_max_items(), lower=1, upper=500, step_increment=1, page_increment=10)
		self.spin_max = Gtk.SpinButton()
		self.spin_max.set_adjustment(adj)
		self.spin_max.set_numeric(True)

		lbl_bind = Gtk.Label(label="Shortcut (GNOME):")
		lbl_bind.set_xalign(0)
		self.entry_bind = Gtk.Entry()
		self.entry_bind.set_text(get_keybinding())
		apply_btn = Gtk.Button.new_with_label("Apply Shortcut")
		apply_btn.connect("clicked", self.on_apply_shortcut)

		self.chk_click_copy = Gtk.CheckButton.new_with_label("Click row copies to clipboard")
		self.chk_click_copy.set_active(get_click_to_copy())
		self.chk_close_copy = Gtk.CheckButton.new_with_label("Close after Copy")
		self.chk_close_copy.set_active(get_close_on_copy())
		self.chk_close_paste = Gtk.CheckButton.new_with_label("Close after Paste")
		self.chk_close_paste.set_active(get_close_on_paste())

		grid.attach(lbl_max, 0, 0, 1, 1)
		grid.attach(self.spin_max, 1, 0, 1, 1)
		grid.attach(lbl_bind, 0, 1, 1, 1)
		grid.attach(self.entry_bind, 1, 1, 1, 1)
		grid.attach(apply_btn, 1, 2, 1, 1)
		grid.attach(self.chk_click_copy, 0, 3, 2, 1)
		grid.attach(self.chk_close_copy, 0, 4, 2, 1)
		grid.attach(self.chk_close_paste, 0, 5, 2, 1)

		self.show_all()

	def on_apply_shortcut(self, _btn) -> None:
		binding = self.entry_bind.get_text().strip()
		if binding:
			set_keybinding(binding)
			apply_gsettings_keybinding(binding)

	def get_values(self) -> Dict[str, str]:
		return {
			"max_items": str(self.spin_max.get_value_as_int()),
			"keybinding": self.entry_bind.get_text().strip(),
			"click_to_copy": self.chk_click_copy.get_active(),
			"close_on_copy": self.chk_close_copy.get_active(),
			"close_on_paste": self.chk_close_paste.get_active(),
		}


class ClipboardPopup(Gtk.Window):
	def __init__(self) -> None:
		super().__init__(title="Clipnux")
		self.set_default_size(680, 460)
		self.set_border_width(8)
		self.set_type_hint(Gdk.WindowTypeHint.DIALOG)
		self.set_skip_taskbar_hint(True)
		self.set_keep_above(True)
		self.set_focus_on_map(True)

		outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
		self.add(outer)

		toolbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
		self.search_entry = Gtk.Entry()
		self.search_entry.set_placeholder_text("Search…")
		self.search_entry.connect("changed", lambda _e: self.populate())
		btn_settings = Gtk.Button.new_with_label("Settings")
		btn_settings.connect("clicked", self.on_settings)
		btn_clear = Gtk.Button.new_with_label("Clear All")
		btn_clear.connect("clicked", self.on_clear_all)
		toolbar.pack_start(self.search_entry, True, True, 0)
		toolbar.pack_end(btn_clear, False, False, 0)
		toolbar.pack_end(btn_settings, False, False, 0)
		outer.pack_start(toolbar, False, False, 0)

		scroller = Gtk.ScrolledWindow()
		scroller.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
		outer.pack_start(scroller, True, True, 0)

		self.list_box = Gtk.ListBox()
		self.list_box.set_selection_mode(Gtk.SelectionMode.SINGLE)
		self.list_box.connect("row-activated", self.on_row_activated)
		scroller.add(self.list_box)

		self._update_activation_mode()
		self.populate()
		self.connect("key-press-event", self.on_key_press)

	def _update_activation_mode(self) -> None:
		self.list_box.set_activate_on_single_click(not get_click_to_copy())

	def on_key_press(self, _widget, event):
		if event.keyval == Gdk.KEY_Escape:
			self.close()
			return True
		if event.keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
			row = self.list_box.get_selected_row()
			if row is not None:
				text = getattr(row, "_clip_text", None)
				if text:
					self.paste_text_and_close(text) if not get_click_to_copy() else self._on_copy(text)
				return True
		return False

	def on_row_activated(self, _listbox, row):
		text = getattr(row, "_clip_text", None)
		if not text:
			return
		if get_click_to_copy():
			self._on_copy(text)
		else:
			self.paste_text_and_close(text)

	def on_clear_all(self, _btn):
		clear_history()
		self.populate()

	def on_settings(self, _btn):
		dlg = SettingsDialog(self)
		resp = dlg.run()
		if resp == Gtk.ResponseType.OK:
			vals = dlg.get_values()
			try:
				set_max_items(int(vals.get("max_items", "50")))
			except Exception:
				pass
			set_click_to_copy(bool(vals.get("click_to_copy", True)))
			set_close_on_copy(bool(vals.get("close_on_copy", False)))
			set_close_on_paste(bool(vals.get("close_on_paste", True)))
		dlg.destroy()
		self._update_activation_mode()
		self.populate()

	def populate(self) -> None:
		query = self.search_entry.get_text().strip().lower() if self.search_entry else ""
		self.list_box.foreach(lambda row: self.list_box.remove(row))
		for item in get_items():
			text = item.get("text", "")
			if query and query not in text.lower():
				continue
			row = self._create_row(text)
			self.list_box.add(row)
		self.list_box.show_all()

	def _create_row(self, text: str) -> Gtk.Widget:
		label = Gtk.Label(label=(text if len(text) < 200 else text[:200] + "…"))
		label.set_xalign(0)
		btn_copy = Gtk.Button.new_with_label("Copy")
		btn_copy.connect("clicked", lambda _b: self._on_copy(text))
		btn_paste = Gtk.Button.new_with_label("Paste")
		btn_paste.connect("clicked", lambda _b: self.paste_text_and_close(text))
		btn_del = Gtk.Button.new_with_label("Delete")
		btn_del.connect("clicked", lambda _b: self.delete_text(text))
		row_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
		row_box.pack_start(label, True, True, 0)
		row_box.pack_end(btn_del, False, False, 0)
		row_box.pack_end(btn_paste, False, False, 0)
		row_box.pack_end(btn_copy, False, False, 0)
		row = Gtk.ListBoxRow()
		row.add(row_box)
		row._clip_text = text
		return row

	def _on_copy(self, text: str) -> None:
		self.copy_to_clipboard(text)
		if get_close_on_copy():
			self.close()

	def delete_text(self, text: str) -> None:
		delete_first_with_text(text)
		self.populate()

	def copy_to_clipboard(self, text: str) -> None:
		if os.environ.get("WAYLAND_DISPLAY") and _has_cmd("wl-copy"):
			_run(["wl-copy"], input_text=text)
			return
		_run(["xclip", "-selection", "clipboard"], input_text=text)

	def paste_text_and_close(self, text: str) -> None:
		self.hide()
		GLib.timeout_add(180, lambda: self._do_paste(text) or False)
		if get_close_on_paste():
			GLib.timeout_add(400, lambda: self.close() or False)

	def _do_paste(self, text: str) -> bool:
		if os.environ.get("WAYLAND_DISPLAY") and _has_cmd("wtype"):
			_run(["wtype", "--", text])
			return True
		if _has_cmd("xdotool"):
			_run(["xdotool", "type", "--delay", "2", "--clearmodifiers", text])
			return True
		self.copy_to_clipboard(text)
		if os.environ.get("WAYLAND_DISPLAY") and _has_cmd("wtype"):
			_run(["wtype", "-M", "ctrl", "v", "-m", "ctrl"])  # best-effort
			return True
		if _has_cmd("xdotool"):
			_run(["xdotool", "key", "--clearmodifiers", "ctrl+v"])  # best-effort
			return True
		return False


def main() -> int:
	win = ClipboardPopup()
	win.show_all()
	win.present()
	Gtk.main()
	return 0


if __name__ == "__main__":
	sys.exit(main()) 
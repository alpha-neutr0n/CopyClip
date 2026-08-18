"""
Clipboard History — macOS menu bar app
----------------------------------------
Keeps a history of the last N items you copy, accessible from a menu bar
icon. Click any item to copy it back to your clipboard.

Setup:
    pip3 install rumps pyobjc

Run:
    python3 clipboard_manager.py
"""

import json
import os

import rumps
from AppKit import NSPasteboard, NSStringPboardType

HISTORY_FILE = os.path.expanduser("~/.clipboard_history.json")
MAX_ITEMS = 15
POLL_INTERVAL = 0.5  # seconds
PREVIEW_LENGTH = 60


class ClipboardApp(rumps.App):
    def __init__(self):
        super().__init__("📋", quit_button=None)
        self.history = []
        self.pasteboard = NSPasteboard.generalPasteboard()
        self.last_change_count = self.pasteboard.changeCount()

        self.load_history()
        self.build_menu()

        self.timer = rumps.Timer(self.check_clipboard, POLL_INTERVAL)
        self.timer.start()

    # ---------- persistence ----------
    def load_history(self):
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE) as f:
                    self.history = json.load(f)
            except Exception:
                self.history = []

    def save_history(self):
        try:
            with open(HISTORY_FILE, "w") as f:
                json.dump(self.history, f)
        except Exception:
            pass

    # ---------- menu ----------
    def build_menu(self):
        self.menu.clear()
        if not self.history:
            self.menu.add(rumps.MenuItem("(empty)"))
        else:
            for item in self.history:
                label = item.replace("\n", " ⏎ ")
                if len(label) > PREVIEW_LENGTH:
                    label = label[: PREVIEW_LENGTH - 3] + "..."
                self.menu.add(
                    rumps.MenuItem(label, callback=self.make_copy_callback(item))
                )
        self.menu.add(rumps.separator)
        self.menu.add(rumps.MenuItem("Clear History", callback=self.clear_history))
        self.menu.add(rumps.MenuItem("Quit", callback=self.quit_app))

    def make_copy_callback(self, text):
        def callback(_sender):
            self.pasteboard.clearContents()
            self.pasteboard.setString_forType_(text, NSStringPboardType)
            # avoid re-capturing the copy we just made
            self.last_change_count = self.pasteboard.changeCount()

        return callback

    # ---------- clipboard polling ----------
    def check_clipboard(self, _timer):
        change_count = self.pasteboard.changeCount()
        if change_count == self.last_change_count:
            return
        self.last_change_count = change_count

        content = self.pasteboard.stringForType_(NSStringPboardType)
        if not content:
            return
        if self.history and self.history[0] == content:
            return

        self.history = [content] + [h for h in self.history if h != content]
        self.history = self.history[:MAX_ITEMS]
        self.save_history()
        self.build_menu()

    # ---------- actions ----------
    def clear_history(self, _sender):
        self.history = []
        self.save_history()
        self.build_menu()

    def quit_app(self, _sender):
        self.save_history()
        rumps.quit_application()


if __name__ == "__main__":
    ClipboardApp().run()


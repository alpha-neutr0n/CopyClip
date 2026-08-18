# CopyClip
CopyClip clone for mac

# Clipboard History — macOS Menu Bar App

A lightweight menu bar app that remembers your last 12 copied text items.
Click any entry in the menu to copy it back to your clipboard. Runs
permanently in the background via macOS `launchd` — starts at login,
survives closing PyCharm/Terminal, and auto-restarts if it ever crashes.

---

## Files

- `clipboard_manager.py` — the app itself
- `~/Library/LaunchAgents/com.local.clipboardhistory.plist` — tells macOS
  to run it automatically
- `~/.clipboard_history.json` — saved history (created automatically)

---

## 1. Install dependencies

Inside your project's virtual environment:

```bash
cd /Users/manikanth.katti/Desktop/pro/clipboard
source ../.venv/bin/activate      # or wherever your venv lives
pip3 install rumps pyobjc
```

## 2. Quick manual test (optional)

```bash
python3 clipboard_manager.py
```

You should see a 📋 icon appear in the menu bar. `Ctrl+C` in the terminal
to stop it. Once confirmed working, set it up to run permanently (below).

## 3. Run permanently in the background (LaunchAgent)

This is what makes it survive closing PyCharm, Terminal, or logging out
and back in.

**a) Find the two paths you need:**

```bash
pwd                 # full path to the folder containing clipboard_manager.py
which python3        # full path to your venv's python3 (venv must be active)
```

**b) Create the LaunchAgent:**

```bash
mkdir -p ~/Library/LaunchAgents
nano ~/Library/LaunchAgents/com.local.clipboardhistory.plist
```

Paste this in, replacing the two `<string>` paths under `ProgramArguments`
with your actual paths from step (a):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.local.clipboardhistory</string>
    <key>ProgramArguments</key>
    <array>
        <string>/Users/manikanth.katti/Desktop/pro/.venv/bin/python3</string>
        <string>/Users/manikanth.katti/Desktop/pro/clipboard/clipboard_manager.py</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/tmp/clipboardhistory.out</string>
    <key>StandardErrorPath</key>
    <string>/tmp/clipboardhistory.err</string>
</dict>
</plist>
```

Save: `Ctrl+O`, Enter, then `Ctrl+X`.

**c) Load it:**

```bash
launchctl load ~/Library/LaunchAgents/com.local.clipboardhistory.plist
```

**d) Confirm it's running:**

```bash
launchctl list | grep clipboardhistory
```

Output should look like:
```
23867   0       com.local.clipboardhistory
```
The first number is the PID (a real number means it's running), the
second is the last exit code (`0` = clean, non-zero = it crashed).

Look for the 📋 icon in your menu bar to confirm.

---

## Everyday use

- **Copy anything** — it's automatically added to the top of the history
- **Click the 📋 icon** → click any item to copy it back to your clipboard
- **Clear History** — wipes the saved list
- History persists across restarts via `~/.clipboard_history.json`

No need to open PyCharm, Terminal, or run anything manually again — it
starts itself at every login.

---

## Managing the background service

| Action | Command |
|---|---|
| Stop it | `launchctl unload ~/Library/LaunchAgents/com.local.clipboardhistory.plist` |
| Start it again | `launchctl load ~/Library/LaunchAgents/com.local.clipboardhistory.plist` |
| Restart (after editing the script) | `launchctl unload ...` then `launchctl load ...` (or `launchctl kickstart -k gui/$(id -u)/com.local.clipboardhistory`) |
| Check if running | `launchctl list \| grep clipboardhistory` |
| View recent output | `cat /tmp/clipboardhistory.out` |
| View recent errors | `cat /tmp/clipboardhistory.err` |
| Remove permanently | Unload it, then `rm ~/Library/LaunchAgents/com.local.clipboardhistory.plist` |

---

## Troubleshooting

**`launchctl list` shows `-` instead of a PID**
The process exited immediately. Check the error log:
```bash
cat /tmp/clipboardhistory.err
```
Most common cause: the plist points to a python3 that doesn't have
`rumps`/`pyobjc` installed (e.g. system python instead of your venv).
Fix by pointing `ProgramArguments` at your venv's python3 (see step 3a).

**No menu bar icon appears**
- Double check both paths in the plist are correct and absolute (no `~`,
  no relative paths, no placeholder text).
- Try running the exact same command manually to see the real error:
  ```bash
  /Users/manikanth.katti/Desktop/pro/.venv/bin/python3 /Users/manikanth.katti/Desktop/pro/clipboard/clipboard_manager.py
  ```

**macOS asks for permissions / pasteboard access seems blocked**
Grant Terminal (or whichever process is running python) access under
System Settings → Privacy & Security → Accessibility / Automation, if
prompted.

---

## Customization

Edit `clipboard_manager.py`:

- `MAX_ITEMS` — how many items to remember (default 12)
- `POLL_INTERVAL` — how often to check the clipboard, in seconds (default 0.5)
- `PREVIEW_LENGTH` — how many characters to show per menu entry (default 60)

After editing, restart the service:
```bash
launchctl unload ~/Library/LaunchAgents/com.local.clipboardhistory.plist
launchctl load ~/Library/LaunchAgents/com.local.clipboardhistory.plist
```

## Limitations

- Only plain text is captured — copied images/files aren't stored (would
  need to handle additional NSPasteboard types).
- History is stored unencrypted in `~/.clipboard_history.json` — avoid
  copying sensitive data like passwords if that's a concern.

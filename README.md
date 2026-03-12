# SwiftBar Plugins

## claude_usage.5m.py

Shows your Claude.ai message usage in the macOS menu bar, refreshing every 5 minutes.

### Setup

1. Install [SwiftBar](https://swiftbar.app) (`brew install swiftbar`)

2. Get your session key:
   - Open [claude.ai](https://claude.ai) in Chrome
   - DevTools → Application → Cookies → `claude.ai`
   - Copy the value of the cookie named `sessionKey`

3. Edit the plugin and paste your key:
   ```python
   SESSION_KEY = "your-session-key-here"
   ```

4. Make it executable and place it in your SwiftBar plugins folder:
   ```sh
   chmod +x claude_usage.5m.py
   cp claude_usage.5m.py ~/Library/Application\ Support/SwiftBar/Plugins/
   ```

### What it shows

- Remaining usage % in the menu bar (color-coded: orange ≥40% used, red ≥85% used)
- Per-window breakdown: 5h and 7d rolling windows
- Time until each window resets

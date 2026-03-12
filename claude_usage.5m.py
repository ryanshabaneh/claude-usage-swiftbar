#!/usr/bin/env python3
# <xbar.title>Claude Usage Monitor</xbar.title>
# <xbar.version>v1.0</xbar.version>
# <xbar.author>ClaudePeek</xbar.author>
# <xbar.desc>Shows your Claude.ai message usage in the menu bar</xbar.desc>
# <xbar.refreshOnOpen>true</xbar.refreshOnOpen>

# ─────────────────────────────────────────
# SETUP (one-time):
#
# 1. Install SwiftBar: https://swiftbar.app
#    or: brew install swiftbar
#
# 2. Get your session key from claude.ai:
#    - Open claude.ai in Chrome
#    - DevTools → Application → Cookies → claude.ai
#    - Copy the value of the cookie named "sessionKey"
#    - Paste it below as SESSION_KEY
#
# 3. Make executable and place in SwiftBar plugin folder:
#    chmod +x claude_usage.5m.py
#    mv claude_usage.5m.py ~/Library/Application\ Support/SwiftBar/Plugins/
#
#    The "5m" refreshes every 5 minutes. Change to "1m" for every minute.
# ─────────────────────────────────────────

SESSION_KEY = "ENTER_SESSION_KEY_HERE"
import json
import sys
import urllib.request
import urllib.error
from datetime import datetime, timezone

CLAUDE_BLUE = "#6B6BFF"
WARN_ORANGE = "#FF8C00"
CRIT_RED    = "#FF3B30"
SOFT_GRAY   = "#999999"
GREEN       = "#30D158"


def fetch(url, cookies):
    req = urllib.request.Request(url)
    req.add_header("Cookie", cookies)
    req.add_header("User-Agent", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36")
    req.add_header("Accept", "application/json, text/plain, */*")
    req.add_header("Referer", "https://claude.ai/")
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode())


def progress_bar(used, limit, width=12):
    if limit == 0:
        return "░" * width
    filled = round((used / limit) * width)
    filled = max(0, min(filled, width))
    return "█" * filled + "░" * (width - filled)


def pct_color(used, limit):
    if limit == 0:
        return None
    p = used / limit
    if p >= 0.85:
        return CRIT_RED
    if p >= 0.60:
        return WARN_ORANGE
    return None


def short_model_name(name):
    name = name.replace("claude-", "")
    # Turn "3-5-sonnet-20241022" -> "3.5 sonnet"
    import re
    name = re.sub(r"-(\d{8})$", "", name)  # strip date suffix
    name = re.sub(r"(\d)-(\d)", r"\1.\2", name)  # 3-5 -> 3.5
    name = name.replace("-", " ")
    return name.title()


def format_reset(reset_str):
    if not reset_str:
        return None
    try:
        reset_dt = datetime.fromisoformat(reset_str.replace("Z", "+00:00"))
        now_utc  = datetime.now(timezone.utc)
        delta    = reset_dt.astimezone(timezone.utc) - now_utc
        mins     = int(delta.total_seconds() / 60)
        if mins <= 0:
            return "resetting soon"
        h, mn = divmod(mins, 60)
        if h:
            return f"resets in {h}h {mn}m"
        return f"resets in {mn}m"
    except Exception:
        return None


def render_error(msg):
    print(f"claude ⚠ | color={CRIT_RED}")
    print("---")
    print(msg)
    print("---")
    print("Open Usage Page | href=https://claude.ai/settings/limits")


def main():
    if SESSION_KEY == "PASTE_YOUR_SESSION_KEY_HERE":
        print(f"claude ⚙ | color={SOFT_GRAY}")
        print("---")
        print("Setup required")
        print("Edit this plugin and paste your sessionKey cookie value")
        print("See comments at the top of the file for instructions")
        print("---")
        print(f"Open Plugin File | bash=open param1=-e param2={__file__} terminal=false")
        return

    cookies = f"sessionKey={SESSION_KEY}"

    try:
        orgs    = fetch("https://claude.ai/api/organizations", cookies)
        org_id  = orgs[0]["uuid"] if orgs else None
        if not org_id:
            render_error("Could not find organization")
            return
        usage = fetch(f"https://claude.ai/api/organizations/{org_id}/usage", cookies)

    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            render_error("Session expired — update your SESSION_KEY")
        else:
            render_error(f"HTTP {e.code} — could not fetch usage data")
        return
    except Exception as e:
        render_error(f"Error: {str(e)[:80]}")
        return

    # Build list of windows that have data
    WINDOWS = [
        ("five_hour",        "5h window"),
        ("seven_day",        "7d window"),
        ("seven_day_opus",   "7d Opus"),
        ("seven_day_sonnet", "7d Sonnet"),
    ]
    windows = []
    for key, label in WINDOWS:
        entry = usage.get(key)
        if entry and entry.get("utilization") is not None:
            windows.append({
                "label": label,
                "pct":   float(entry["utilization"]),
                "reset": entry.get("resets_at", ""),
            })

    if not windows:
        render_error("No usage data found — API response structure may have changed")
        return

    # Menu bar: show most-constrained window
    worst = max(windows, key=lambda w: w["pct"])
    color = pct_color(worst["pct"], 100)
    remaining = int(100 - worst["pct"])

    color_part = f" color={color}" if color else ""
    print(f"{remaining}% | symbolName=sparkles size=13{color_part}")

    # Dropdown
    print("---")
    print(f"Claude Usage | size=13")
    print(f"Updated {datetime.now().strftime('%H:%M:%S')} | size=11 color={SOFT_GRAY}")
    print("---")

    for w in windows:
        pct       = w["pct"]
        col       = pct_color(pct, 100)
        bar       = progress_bar(pct, 100)
        reset_str = format_reset(w["reset"])
        col_part  = f" color={col}" if col else ""

        print(f"{w['label']} — {int(pct)}% | size=12{col_part}")
        print(f"{bar}  {int(pct)}% used | size=11 font=Menlo{col_part}")
        if reset_str:
            print(f"{reset_str} | size=10 color={SOFT_GRAY}")
        print("---")

    print("Refresh Now | refresh=true")


if __name__ == "__main__":
    main()

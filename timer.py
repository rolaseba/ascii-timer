#!/usr/bin/env python3
"""
ascii_timer.py — ASCII timer with countdown or count-up mode.

Usage:
    ./timer.py 1h 30m 15s              # countdown (default)
    ./timer.py -u 25m                  # count-up (up), no limit
    ./timer.py --up 10m                # same, long form
    ./timer.py 2h                      # 2-hour countdown
    ./timer.py --help

Accepted time formats: combinations of h (hours), m (minutes),
s (seconds) — e.g. "1h30m", "45s", "2h5m10s". A bare number is
interpreted as seconds.

Controls:
    Ctrl+C to cancel. Plays a terminal bell when finished.
"""

import sys
import time
import signal
import argparse
import re


DIGITS = {
    "0": ["██████", "██  ██", "██  ██", "██  ██", "██████"],
    "1": ["  ██  ", "████  ", "  ██  ", "  ██  ", "██████"],
    "2": ["██████", "    ██", "██████", "██    ", "██████"],
    "3": ["██████", "    ██", "██████", "    ██", "██████"],
    "4": ["██  ██", "██  ██", "██████", "    ██", "    ██"],
    "5": ["██████", "██    ", "██████", "    ██", "██████"],
    "6": ["██████", "██    ", "██████", "██  ██", "██████"],
    "7": ["██████", "    ██", "    ██", "    ██", "    ██"],
    "8": ["██████", "██  ██", "██████", "██  ██", "██████"],
    "9": ["██████", "██  ██", "██████", "    ██", "██████"],
    ":": ["      ", "  ███ ", "  ███ ", "  ███ ", "      "],
}

COLON_BLINK = ["      ", "      ", "  ███ ", "      ", "      "]


def parse_time_args(tokens):
    """Convert tokens like '1h', '30m', '15s' or '1h30m' into total seconds."""
    total = 0
    found = False
    pattern = re.compile(r"(\d+)\s*([hms]?)", re.IGNORECASE)
    for tok in tokens:
        for num, unit in pattern.findall(tok):
            if not num:
                continue
            n = int(num)
            u = unit.lower()
            if u == "h":
                total += n * 3600
            elif u == "m":
                total += n * 60
            else:
                total += n
            found = True
    if not found:
        raise ValueError("No valid time specified.")
    return total


def format_hms(seconds):
    h, rem = divmod(max(0, seconds), 3600)
    m, s = divmod(rem, 60)
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def clear_screen():
    print("\033[2J\033[H", end="")


def draw(seconds_left, total, up=False):
    blink_on = int(time.time() * 2) % 2 == 0
    text = format_hms(int(seconds_left))
    # Blink the colons
    glyphs = []
    for ch in text:
        if ch == ":" and not blink_on:
            glyphs.append(COLON_BLINK)
        else:
            glyphs.append(DIGITS[ch])
    rows = [""] * 5
    for g in glyphs:
        for i in range(5):
            rows[i] += g[i] + " "

    mode = "COUNT-UP" if up else "COUNTDOWN"
    pct = "" if up else f"  [{int(100 * (total - seconds_left) / max(total,1)):3d}%)"

    lines = [
        "",
        f"  ⏱  {mode}{' — NO LIMIT' if up and total is None else ''}",
        "",
    ]
    lines += [f"   {r}" for r in rows]
    lines += [
        "",
        f"   {text}{pct}",
        "",
        "   Ctrl+C to cancel",
    ]
    clear_screen()
    print("\n".join(lines), flush=True)


def beep(n=3):
    for _ in range(n):
        print("\a", end="", flush=True)
        time.sleep(0.4)


def main():
    ap = argparse.ArgumentParser(
        description="ASCII timer with countdown or count-up mode.",
        epilog='Examples: timer.py 1h 30m 15s · timer.py -u 25m · timer.py 90',
    )
    ap.add_argument("time", nargs="*", help='Time: e.g. "1h 30m 15s", "45s"')
    ap.add_argument("-u", "--up", action="store_true",
                    help="Count up (if no time is given, runs with no limit)")
    args = ap.parse_args()

    try:
        total = parse_time_args(args.time)
    except ValueError:
        if args.up and not args.time:
            total = 0  # count-up with no limit
        else:
            ap.error("No valid time specified.")

    up = args.up

    def on_sigint(sig, frame):
        print("\n\n⏹  Timer cancelled.\n")
        sys.exit(130)

    signal.signal(signal.SIGINT, on_sigint)

    if up:
        limit = total if total > 0 else None
        start = time.monotonic()
        while True:
            elapsed = int(time.monotonic() - start)
            if limit is not None and elapsed >= limit:
                draw(limit, limit, up=True)
                print("\n\n✅ Time is up!\n")
                beep()
                break
            draw(elapsed, limit, up=True)
            time.sleep(0.25)
    else:
        if total <= 0:
            ap.error("A countdown requires a duration.")
        end = time.monotonic() + total
        while True:
            remaining = int(round(end - time.monotonic()))
            if remaining <= 0:
                break
            draw(remaining, total)
            time.sleep(0.25)
        draw(0, total)
        print("\n\n✅ Time is up!\n")
        beep()


if __name__ == "__main__":
    main()

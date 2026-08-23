# ⏱ ASCII Timer

A terminal timer with giant ASCII block digits, supporting countdown and count-up modes.

![Timer screenshot](pics/timer.png)

## Usage

```bash
./timer.py 1h 30m 15s     # countdown of 1h 30min 15s
./timer.py 25m            # 25-minute countdown
./timer.py 90             # 90-second countdown
./timer.py -u 10m         # count up until reaching 10 minutes
./timer.py -u             # count up with no limit (Ctrl+C to stop)
```

## Accepted formats

Combinations of `h` (hours), `m` (minutes) and `s` (seconds):
`1h30m`, `45s`, `2h5m10s`. A bare number means seconds.

## Controls

- `Ctrl+C` cancels the timer.
- When finished, it rings the terminal bell (`\a`) and shows ✅.

## Requirements

Python 3 standard library only — no external dependencies.

## License

MIT — see [LICENSE](LICENSE).

import sys
from datetime import datetime

# Dollars per million tokens.
NEW_RATE = 0.15
CACHED_RATE = 0.003
OUT_RATE = 0.60

USAGE = "usage: cost.py NEW CACHED OUT TIME"


def cost(new, cached, out, when):
    total = (new * NEW_RATE + cached * CACHED_RATE + out * OUT_RATE) / 1_000_000
    hour = when.hour
    weekdays = when.weekday() < 5
    if weekdays and ((1 <= hour < 4) or (6 <= hour < 10)):
        total *= 2
    return total


def main(argv):
    if len(argv) != 4:
        print(USAGE, file=sys.stderr)
        return 2
    new, cached, out = (float(x) for x in argv[:3])
    when = datetime.fromisoformat(argv[3])
    print(f"{cost(new, cached, out, when):.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

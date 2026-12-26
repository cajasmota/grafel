#!/usr/bin/env python3
"""Print the peak memory of a memory log and how long it stayed high.

Each line holds: seconds, processes, RSS MB, own MB, CPU seconds so far,
separated by tabs. A sample holds until the next one. Lines that start
with # are skipped.
"""
import json
import sys


def read_samples(path):
    samples = []
    with open(path) as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            fields = line.split("\t")
            if len(fields) != 5:
                sys.exit(f"{path}:{n}: expected 5 tab-separated fields, got {len(fields)}")
            t, procs, rss, own, cpu = (float(x) for x in fields)
            # Before the first process starts, the samples say nothing about the run.
            if procs > 0:
                samples.append((t, rss, own, cpu))
    return samples


def summarise(samples):
    area = 0.0
    above = 0.0
    for cur, nxt in zip(samples, samples[1:]):
        dt = nxt[0] - cur[0]
        area += dt * cur[2]
        if cur[1] > 1000:
            above += dt
    return {
        "seconds": round(samples[-1][0] - samples[0][0], 2),
        "cpu": round(samples[-1][3] - samples[0][3], 2),
        "peak_rss": round(max(s[1] for s in samples)),
        "peak_own": round(max(s[2] for s in samples)),
        "area_own": round(area / 1000, 2),
        "above_1gb": round(above, 2),
    }


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: memlog.py FILE")
    samples = read_samples(sys.argv[1])
    if not samples:
        sys.exit("no samples")
    print(json.dumps(summarise(samples)))


if __name__ == "__main__":
    main()

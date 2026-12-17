#!/usr/bin/env python3
"""Run the pre-registered job list with a bounded process pool.

Usage: python3 src/run_jobs.py [batch1|batch2|all]
Skips a job whose data/jobs/<name>.json already exists.
"""
import concurrent.futures as cf
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PY = sys.executable
EXP = str(HERE / "experiment.py")

VOYNICH = ["ZL", "IT"]
TEXT = ["LATIN", "ITALIAN", "NAIBBE", "TIMM"]
ALL = VOYNICH + TEXT


def job(name, *args):
    return name, [PY, EXP, "--name", name, *args]


def batch1():
    jobs = []
    for c in ALL:
        jobs.append(job(f"word-{c}", "--level", "word", "--corpus", c))
    for c in ALL:
        jobs.append(job(f"word-cap250-{c}", "--level", "word", "--corpus", c, "--vocab-cap", "250"))
    jobs.append(job("word-CurrierA-ZL", "--level", "word", "--corpus", "ZL", "--currier", "A"))
    jobs.append(job("word-CurrierB-ZL", "--level", "word", "--corpus", "ZL", "--currier", "B"))
    for c in ALL:
        jobs.append(job(f"glyph-{c}", "--level", "glyph", "--corpus", c))
    for c in ALL:
        jobs.append(job(f"glyph-letter90k-{c}", "--level", "glyph", "--corpus", c,
                        "--target", "90000", "--target-letters"))
    return jobs


def batch2():
    jobs = []
    for c in ALL:
        jobs.append(job(f"word-Sword-{c}", "--level", "word", "--corpus", c,
                        "--shuffle", "sword", "--k-from", f"data/jobs/word-{c}.json"))
    for c in ALL:
        jobs.append(job(f"glyph-Sglyph-{c}", "--level", "glyph", "--corpus", c,
                        "--shuffle", "sglyph", "--k-from", f"data/jobs/glyph-{c}.json"))
    for c in ALL:
        jobs.append(job(f"glyph-Sword-{c}", "--level", "glyph", "--corpus", c,
                        "--shuffle", "sword", "--k-from", f"data/jobs/glyph-{c}.json"))
    return jobs


def run_one(item):
    name, cmd = item
    out = ROOT / "data" / "jobs" / f"{name}.json"
    if out.exists():
        return name, "skip", 0.0
    logdir = ROOT / "data" / "logs"
    logdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with open(logdir / f"{name}.log", "w") as fh:
        r = subprocess.run(cmd, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT)
    return name, "ok" if r.returncode == 0 else f"FAIL {r.returncode}", time.time() - t0


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    jobs = []
    if which in ("batch1", "all"):
        jobs += batch1()
    if which in ("batch2", "all"):
        jobs += batch2()
    if which == "batch2":
        # dependency check: shuffle jobs reuse the selected K of the real runs
        missing = []
        for c in ALL:
            for ref in (f"word-{c}", f"glyph-{c}"):
                if not (ROOT / "data" / "jobs" / f"{ref}.json").exists():
                    missing.append(ref)
        if missing:
            print("missing dependencies:", sorted(set(missing)))
            sys.exit(1)
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        for name, status, dt in ex.map(run_one, jobs):
            print(f"{name:28s} {status:8s} {dt:7.1f}s", flush=True)


if __name__ == "__main__":
    main()

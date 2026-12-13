"""Run extract.py for each country as soon as its download is verified (polls the manifest).

Runs up to N_PAR extractions concurrently (each a separate process); exits when every
country in the source JSON is either extracted or failed to download.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
N_PAR = int(sys.argv[1]) if len(sys.argv) > 1 else 2


def main():
    root = WORK.parents[2]
    ccs = [s["country"] for s in json.load(open(root / "Phase_B_Baseline/data/geofabrik_250101_sources.json"))]
    running, done = {}, set()
    for cc in ccs:
        if (WORK / "cache/extract" / f"{cc}.gpkg").exists():
            done.add(cc)
    while True:
        man = json.load(open(WORK / "logs/download_manifest.json")) if (WORK / "logs/download_manifest.json").exists() else {}
        for cc, p in list(running.items()):
            if p.poll() is not None:
                print(f"{time.strftime('%H:%M:%S')} {cc} extract rc={p.returncode}", flush=True)
                done.add(cc)
                del running[cc]
        for cc in ccs:
            if cc in done or cc in running or len(running) >= N_PAR:
                continue
            st = man.get(cc, {}).get("status")
            if st == "failed":
                done.add(cc)
                print(f"{cc}: download failed, skipped", flush=True)
            elif st == "ok":
                logf = open(WORK / "logs" / f"extract_{cc}.log", "w")
                running[cc] = subprocess.Popen([sys.executable, "-u", str(WORK / "src/extract.py"), cc],
                                               stdout=logf, stderr=subprocess.STDOUT, cwd=str(WORK))
                print(f"{time.strftime('%H:%M:%S')} {cc} extract started", flush=True)
        if len(done) == len(ccs):
            break
        time.sleep(20)
    print("ALL EXTRACTS DONE", flush=True)


if __name__ == "__main__":
    main()

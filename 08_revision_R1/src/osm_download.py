"""Sequential download of Geofabrik 250101 extracts with size + SHA-256 verification.

Writes cache/pbf/<file>, and logs/download_manifest.json (one entry per country).
Generic User-Agent, no personal data. Resumable: skips files already verified.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
ROOT = WORK.parents[2]
SRC_JSON = ROOT / "Phase_B_Baseline/data/geofabrik_250101_sources.json"
PBF = WORK / "cache/pbf"
MANIFEST = WORK / "logs/download_manifest.json"
UA = "echo-dc-research-client"
BUDGET_S = 8 * 3600


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def final_url(url):
    out = subprocess.run(["curl", "-sIL", "-A", UA, "-o", "/dev/null", "-w", "%{url_effective}", url],
                         capture_output=True, text=True, timeout=120)
    return out.stdout.strip()


def main():
    PBF.mkdir(parents=True, exist_ok=True)
    src = json.load(open(SRC_JSON))
    man = json.load(open(MANIFEST)) if MANIFEST.exists() else {}
    t_start = time.time()
    total_bytes = sum(s["bytes"] for s in src)
    done_bytes = 0
    for s in src:
        cc, url, size = s["country"], s["url"], s["bytes"]
        fn = PBF / url.rsplit("/", 1)[1]
        if cc in man and man[cc].get("status") == "ok" and fn.exists() and fn.stat().st_size == size:
            print(f"{cc}: already ok", flush=True)
            continue
        try:
            furl = final_url(url)
            t0 = time.time()
            ts = datetime.now(timezone.utc).isoformat()
            r = subprocess.run(["curl", "-sSL", "--fail", "-A", UA, "--retry", "3", "-C", "-",
                                "-o", str(fn), url], capture_output=True, text=True)
            dt = time.time() - t0
            if r.returncode != 0:
                raise RuntimeError(f"curl rc={r.returncode}: {r.stderr.strip()[:300]}")
            got = fn.stat().st_size
            if got != size:
                raise RuntimeError(f"size mismatch: got {got}, expected {size}")
            h = sha256(fn)
            man[cc] = dict(status="ok", url=url, final_url=furl, bytes=got, expected_bytes=size,
                           last_modified=s["last_modified"], sha256=h, download_started_utc=ts,
                           download_seconds=round(dt, 1), mbps=round(got / dt / 1e6, 2), file=fn.name)
            done_bytes += got
            print(f"{cc}: ok {got} B in {dt:.0f}s ({got/dt/1e6:.1f} MB/s)", flush=True)
        except Exception as e:  # stop this country, record, continue
            man[cc] = dict(status="failed", url=url, error=str(e),
                           attempted_utc=datetime.now(timezone.utc).isoformat())
            print(f"{cc}: FAILED {e}", flush=True)
        json.dump(man, open(MANIFEST, "w"), indent=1)
        el = time.time() - t_start
        if done_bytes > 0:
            eta = el / done_bytes * (total_bytes - sum(m.get("bytes", 0) for m in man.values()
                                                       if m.get("status") == "ok"))
            print(f"  elapsed {el:.0f}s, est remaining download {eta:.0f}s", flush=True)
            if el + eta > BUDGET_S * 0.6:
                print("STOP: projected download exceeds budget", flush=True)
                sys.exit(2)


if __name__ == "__main__":
    main()

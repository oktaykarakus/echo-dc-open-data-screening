"""Write PROVENANCE.md from logs/download_manifest.json and logs/extract_timing.jsonl."""
import json
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]


def main():
    man = json.load(open(WORK / "logs/download_manifest.json"))
    L = ["# PROVENANCE — EXP-5 OSM anchor extraction", "",
         "Data: OpenStreetMap, Geofabrik dated extracts, snapshot 250101 (1 January 2025), "
         "the same snapshot as the project's road indicators.", "",
         "**Attribution:** © OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright).", "",
         "**Redistribution:** derived per-record counts and distances (results/*.csv) may be shared with the "
         "attribution above. The raw PBF extracts (cache/pbf) are kept locally for reproducibility only and are "
         "never redistributed.", "",
         "Downloaded sequentially with User-Agent `echo-dc-research-client` (no personal data). "
         "Sizes verified against Phase_B_Baseline/data/geofabrik_250101_sources.json.", "",
         "| country | status | source URL | final (redirected) URL | bytes | Last-Modified | SHA-256 | download start (UTC) | s |",
         "|---|---|---|---|---|---|---|---|---|"]
    for cc, m in man.items():
        if m.get("status") == "ok":
            L.append(f"| {cc} | ok | {m['url']} | {m['final_url']} | {m['bytes']} | {m['last_modified']} | "
                     f"`{m['sha256']}` | {m['download_started_utc']} | {m['download_seconds']} |")
        else:
            L.append(f"| {cc} | {m.get('status')} | {m['url']} | | | | | {m.get('attempted_utc','')} | "
                     f"error: {m.get('error','')} |")
    tf = WORK / "logs/extract_timing.jsonl"
    if tf.exists():
        L += ["", "## Extraction (GDAL OSM driver, src/osmconf.ini; layers points + multipolygons, attribute filter)", "",
              "| country | objects | points s | multipolygons s |", "|---|---|---|---|"]
        seen = {}
        for line in open(tf):
            r = json.loads(line)
            seen[r["country"]] = r
        for cc, r in seen.items():
            L.append(f"| {cc} | {r['n_objects']} | {r['points']} | {r['multipolygons']} |")
    extra = WORK / "logs/provenance_notes.md"
    if extra.exists():
        L += ["", extra.read_text()]
    (WORK / "PROVENANCE.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build blocked-manifest.json for the Episode 1 assembly.

Sources (all in keyframe-engine/, one level up from this script):
  - vec-out/verify-report.json  — per-block verify result + fail reasons
  - ep01-keyframe-script-POSED3.json — per-block durations (the timeline)
  - vec_chain_data.json         — block_plates (mapped background plate per block)

The manifest is the single source assemble_ep01.py reads: the full 176-block
ordered list with status, POSED3 duration, and mapped plate, plus the FAIL
list with reasons. Re-run this after any re-verify (e.g. after a Pass 2
render changes block statuses) and the assembly picks it up.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
KE = HERE.parent

verify = json.loads((KE / "vec-out" / "verify-report.json").read_text())
posed3 = json.loads((KE / "ep01-keyframe-script-POSED3.json").read_text())
chain = json.loads((KE / "vec_chain_data.json").read_text())

blocks3 = posed3["blocks"]
plates = chain.get("block_plates", {})

STATUS_MAP = {
    "PERFORM": "perform",
    "PLATE-ONLY": "plate-only",
    "VEHICLE": "vehicle",
    "PROP": "prop",
    "FAIL": "fail",
}

rows = []
blocked = []
for row in verify["blocks"]:
    idx = row["block"]
    status = STATUS_MAP[row["result"]]
    plate = plates.get(str(idx))
    duration = float(blocks3[idx]["duration"])
    if status == "fail":
        default = "skip"  # rendered-only assembly (Ryan, 2026-12-30): no holds
    else:
        default = "render"
    rows.append({
        "block": idx,
        "beat": row.get("beat"),
        "status": status,
        "duration_s": duration,
        "plate": plate,
        "assembly_default": default,
    })
    if status == "fail":
        blocked.append({
            "block": idx,
            "beat": row.get("beat"),
            "reason": row.get("reason", ""),
            "duration_s": duration,
            "plate": plate,
            "assembly_default": default,
        })

rows.sort(key=lambda r: r["block"])
blocked.sort(key=lambda r: r["block"])

manifest = {
    "episode": "EP01 - Paka's Gambit",
    "sources": {
        "verify": "keyframe-engine/vec-out/verify-report.json",
        "timing": "keyframe-engine/ep01-keyframe-script-POSED3.json",
        "plates": "keyframe-engine/vec_chain_data.json (block_plates)",
    },
    "counts": {
        "perform": verify["counts"]["perform"],
        "plate-only": verify["counts"]["plate-only"],
        "vehicle": verify["counts"]["vehicle"],
        "prop": verify["counts"]["prop"],
        "fail": verify["counts"]["fail"],
        "total": len(rows),
    },
    "body_duration_s": round(sum(r["duration_s"] for r in rows), 4),
    "blocked": blocked,
    "blocks": rows,
}

out = HERE / "blocked-manifest.json"
out.write_text(json.dumps(manifest, indent=1))
print(f"wrote {out}")
print(f"counts: {manifest['counts']}")
print(f"body duration: {manifest['body_duration_s']}s over {len(rows)} blocks")
print(f"blocked: {len(blocked)} "
      f"(assembly_default 'skip' — excluded from the rendered-only assembly)")

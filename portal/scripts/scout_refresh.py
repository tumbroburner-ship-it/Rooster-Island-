#!/usr/bin/env python3
"""Repair scout — the repair agent's 12-hour upstream refresh.

Run by .github/workflows/repair-scout.yml every 12 hours (and by
hand: `python3 portal/scripts/scout_refresh.py`). Standard library
only, no API key — the public GitHub API, twice a day, is far
under the unauthenticated limit.

For every tool in repair-bank/UPSTREAM.yaml (the open source the
studio stack actually runs, with our pinned versions), the scout
asks the GitHub releases API — tags where a repo has no releases —
for what's new since the bank's last refresh, compares against our
pin, and regenerates repair-bank/BANK.md: per tool, our version,
the latest upstream version, the new releases in the window, and a
FLAGS section listing anything newer than our pin (a patch release
against a pinned tool is a bug-fix candidate for the repair agent).
An unpinned tool is flagged with its latest upstream version until
a pin is recorded — the flag is the standing reminder that we run
it untracked. Flags are state-based, never window-based, so a
refresh with unchanged upstream data changes nothing.

State lives in repair-bank/STATE.yaml (last refresh, latest seen
per tool, current flags). Writes are idempotent like the tick's:
files change only when their content does, and SCOUT-LOG.md gains
a line only when a refresh found something.

Failure handling: a rate limit or network failure never breaks the
repo. Partial failures are noted per-tool and the run logs
SCOUT-DEGRADED; total failure logs SCOUT-DEGRADED and writes no
bank. Exit code is 0 either way.

Offline mode: `--fixtures DIR` reads recorded API responses from
DIR/<owner>__<repo>.json ({"releases": [...], "tags": [...]})
instead of the network — used by the integration runner and for
testing where the API is unreachable.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

PORTAL = Path(__file__).resolve().parent.parent
BANK = PORTAL / "repair-bank"
UA = {"User-Agent": "rooster-island-repair-scout",
      "Accept": "application/vnd.github+json"}
NO_FLAGS_LINE = "No upstream flags — every pin is current."


def load_json(path, default):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def dump_json(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def write_if_changed(path, text):
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.write_text(text, encoding="utf-8")
    return True


def version_of(tag):
    """First dotted-number run in a tag: 'v0.48.0' -> (0,48,0),
    'n7.1' -> (7,1), '4.3-stable' -> (4,3), 'v20240930' -> (20240930,)."""
    m = re.search(r"\d+(?:\.\d+)*", tag or "")
    if not m:
        return None
    return tuple(int(x) for x in m.group(0).split("."))


def version_str(vt):
    return ".".join(str(x) for x in vt)


def flag_kind(pin_vt, latest_vt):
    n = max(len(pin_vt), len(latest_vt))
    a = pin_vt + (0,) * (n - len(pin_vt))
    b = latest_vt + (0,) * (n - len(latest_vt))
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return ("major", "minor", "patch")[min(i, 2)]
    return None


def parse_dt(text):
    if not text:
        return None
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None


def fetch(repo, fixtures):
    """Return (releases, tags, error). Releases is a list of dicts
    (tag, date, url, prerelease); tags a list of tag strings."""
    if fixtures is not None:
        path = fixtures / (repo.replace("/", "__") + ".json")
        if not path.exists():
            return [], [], f"no fixture for {repo}"
        data = json.loads(path.read_text(encoding="utf-8"))
        releases = [{"tag": r.get("tag_name", ""), "date": r.get("published_at"),
                     "url": r.get("html_url", ""),
                     "prerelease": bool(r.get("prerelease"))}
                    for r in data.get("releases", []) if not r.get("draft")]
        return releases, [t.get("name", "") for t in data.get("tags", [])], None
    base = f"https://api.github.com/repos/{repo}"
    try:
        req = urllib.request.Request(f"{base}/releases?per_page=10",
                                     headers=UA)
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        releases = [{"tag": r.get("tag_name", ""), "date": r.get("published_at"),
                     "url": r.get("html_url", ""),
                     "prerelease": bool(r.get("prerelease"))}
                    for r in raw if not r.get("draft")]
        if releases:
            return releases, [], None
        req = urllib.request.Request(f"{base}/tags?per_page=10", headers=UA)
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        return [], [t.get("name", "") for t in raw], None
    except (urllib.error.URLError, OSError, ValueError) as exc:
        return [], [], f"{type(exc).__name__}: {exc}"


def latest_of(releases, tags):
    """(version_tuple, tag, date, url) of the newest release/tag."""
    cands = []
    for r in releases:
        vt = version_of(r["tag"])
        if vt:
            cands.append((vt, r["tag"], r["date"], r["url"],
                          r["prerelease"]))
    if cands:
        stable = [c for c in cands if not c[4]]
        pool = stable or cands
        best = max(pool, key=lambda c: c[0])
        return best[0], best[1], best[2], best[3]
    tag_vts = [(version_of(t), t) for t in tags]
    tag_vts = [(vt, t) for vt, t in tag_vts if vt]
    if tag_vts:
        vt, tag = max(tag_vts, key=lambda c: c[0])
        return vt, tag, None, ""
    return None, "", None, ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixtures", type=Path, default=None,
                    help="offline mode: read recorded API responses "
                         "from this directory")
    args = ap.parse_args()

    registry = load_json(BANK / "UPSTREAM.yaml", {"tools": []})
    state = load_json(BANK / "STATE.yaml",
                      {"last_refresh": None, "tools": {}, "flags": []})
    now = datetime.now(timezone.utc)
    since = parse_dt(state.get("last_refresh")) or (now - timedelta(days=14))

    results = {}
    failures = {}
    for tool in registry["tools"]:
        releases, tags, err = fetch(tool["repo"], args.fixtures)
        if err:
            failures[tool["tool"]] = err
            continue
        vt, tag, date, url = latest_of(releases, tags)
        new = [r for r in releases
               if (parse_dt(r["date"]) or datetime.min.replace(
                   tzinfo=timezone.utc)) > since]
        results[tool["tool"]] = {
            "tool": tool, "latest_vt": vt, "latest_tag": tag,
            "latest_date": date, "latest_url": url, "new": new,
        }

    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    if not results:  # every lookup failed — degrade, never break
        line = f"- {stamp} — SCOUT-DEGRADED: all lookups failed " \
               f"({'; '.join(sorted(failures))}) — bank untouched"
        with (BANK / "SCOUT-LOG.md").open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")
        print(f"scout: SCOUT-DEGRADED — all lookups failed, exit 0")
        return 0

    # Flags.
    flag_lines = []
    for name, r in results.items():
        tool = r["tool"]
        pin = tool["pinned_version"]
        if r["latest_vt"] is None:
            continue
        latest = version_str(r["latest_vt"])
        if pin == "unpinned":
            flag_lines.append(
                f"- 🚩 **{name}**: unpinned — latest upstream "
                f"**{latest}** (`{r['latest_tag']}`); we track no pin "
                f"for this tool. {r['latest_url']}")
        else:
            pin_vt = version_of(pin)
            if pin_vt and r["latest_vt"] > pin_vt:
                kind = flag_kind(pin_vt, r["latest_vt"])
                note = (" — bug-fix candidate" if kind == "patch" else "")
                flag_lines.append(
                    f"- 🚩 **{name}**: ours **{pin}** → latest "
                    f"**{latest}** ({kind} release{note}). "
                    f"{r['latest_url']}")

    # Did this refresh find anything?
    latest_seen = {name: (version_str(r["latest_vt"])
                          if r["latest_vt"] else None)
                   for name, r in results.items()}
    old_seen = state.get("tools", {})
    seen_changed = any(old_seen.get(k) != v
                       for k, v in latest_seen.items())
    any_new = any(r["new"] for r in results.values())
    flags_changed = flag_lines != state.get("flags", [])
    found = any_new or seen_changed or flags_changed or bool(failures)

    if not found:
        print("scout: no changes")
        return 0

    # Regenerate BANK.md.
    lines = [
        "# Repair Bank — upstream knowledge",
        "",
        "Generated by portal/scripts/scout_refresh.py — do not edit by hand.",
        f"Registry: repair-bank/UPSTREAM.yaml · Refreshed: {stamp}",
        "The scout runs every 12 hours; in production this bank is never",
        "more than 12 hours stale. The repair agent reads the FLAGS",
        "section FIRST on every dispatch (portal/REPAIR-AGENT.md).",
        "",
        "## Flags",
        "",
        "<!-- FLAGS-START -->",
        *(flag_lines or [NO_FLAGS_LINE]),
        "<!-- FLAGS-END -->",
        "",
        "## Per-tool detail",
        "",
    ]
    for tool in registry["tools"]:
        name = tool["tool"]
        lines.append(f"### {name}")
        lines.append(f"- Ours: **{tool['pinned_version']}** — "
                     f"{tool['pinned_note']}")
        if name in failures:
            lines.append(f"- Latest upstream: lookup failed "
                         f"({failures[name]})")
        elif name in results:
            r = results[name]
            if r["latest_vt"]:
                when = f", {r['latest_date']}" if r["latest_date"] else ""
                lines.append(f"- Latest upstream: "
                             f"**{version_str(r['latest_vt'])}** "
                             f"(`{r['latest_tag']}`{when}) — {r['latest_url']}")
            else:
                lines.append("- Latest upstream: none found")
            if r["new"]:
                lines.append("- New since last refresh:")
                for rel in r["new"]:
                    lines.append(f"  - `{rel['tag']}` — {rel['date']} — "
                                 f"{rel['url']}")
            else:
                lines.append("- New since last refresh: none")
        lines.append(f"- Repo: `{tool['repo']}` · Feed: {tool['releases_feed']}")
        lines.append(f"- Used for: {tool['used_for']}")
        lines.append("")
    write_if_changed(BANK / "BANK.md", "\n".join(lines).rstrip("\n") + "\n")

    new_state = {"last_refresh": stamp,
                 "tools": {**old_seen, **latest_seen},
                 "flags": flag_lines}
    write_if_changed(BANK / "STATE.yaml", dump_json(new_state))

    summary = (f"{len(flag_lines)} flag(s), "
               f"{sum(len(r['new']) for r in results.values())} new "
               f"release(s), {len(results)} tool(s) checked")
    if failures:
        summary += (f"; SCOUT-DEGRADED (partial): "
                    f"{', '.join(sorted(failures))}")
    with (BANK / "SCOUT-LOG.md").open("a", encoding="utf-8") as fh:
        fh.write(f"- {stamp} — scout refresh: {summary}\n")
    print(f"scout: {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

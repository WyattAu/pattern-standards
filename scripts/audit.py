#!/usr/bin/env python3
"""audit: preventive routing of estate repos through decision-graph refusals.

Theory-as-prediction (track C, 2026-12-27): the router answers "what
pattern for this task?"; audit answers "which R-edges is this repo
ALREADY sitting behind?" — routing the manifest instead of the task,
so refusals surface before the incident that would have earned them.

Advisory only: exit 0 always; findings are proposals with file:line
evidence, never failures (EP-8: the lint proposes, the operator
extracts). Each check cites its node and the incident class that
motivated the mechanism.

Checks v1:
  unbounded-cache   — cache/store code with no TTL/eviction/quota marker
                      -> N33 (regenerable resource bounding)
  bare-json-state   — serde_json persisted to a file without the
                      estate.data envelope marker -> N32 (durable state
                      placement; inc-clawdius-bare-json-state class)
  detached-no-marker — setsid/nohup detachment with no completion-marker
                      echo -> N08/N28 supervision (inc-setsid-relative-cd
                      class: liveness proven by artifact, not process list)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

CACHE_RE = re.compile(r"\b(cache|Cache)\b")
BOUND_RE = re.compile(r"\b(ttl|TTL|evict|Evict|prune|Prune|quota|Quota|max_entries|max_size|bound)\b")
JSON_WRITE_RE = re.compile(r"serde_json::(to_writer|to_string|to_vec|to_pretty)")
FILE_WRITE_RE = re.compile(r"fs::write|File::create|OpenOptions|persist\(")
ENVELOPE_RE = re.compile(r"estate\.data")
DETACH_RE = re.compile(r"setsid|nohup")
MARKER_RE = re.compile(r"(DONE|EXIT|complete[d]?|marker)")


def find_files(root: str, exts: tuple[str, ...]) -> list[str]:
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in (
            "target", ".git", "node_modules", "vendor", ".dep_spec", "benches")]
        for fn in filenames:
            if fn.endswith(exts):
                out.append(os.path.join(dirpath, fn))
    return out


def read(path: str) -> str:
    try:
        with open(path, errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def audit_repo(root: str) -> list[dict]:
    findings: list[dict] = []
    for path in find_files(root, (".rs",)):
        text = read(path)
        if "test" in path.split("/")[-1] or "/tests/" in path:
            continue
        rel = os.path.relpath(path, root)
        # unbounded-cache: cache-named code with no bounding marker in-file
        if CACHE_RE.search(text) and not BOUND_RE.search(text):
            line_no = text[: CACHE_RE.search(text).start()].count("\n") + 1
            findings.append({
                "check": "unbounded-cache", "node": "N33", "file": rel,
                "line": line_no,
                "rule": "N33 R: unbounded caches — name a TTL/quota/eviction bound"})
        # bare-json-state: serde_json persisted to a FILE without the
        # estate.data envelope (to_string alone is API/log serialization)
        if JSON_WRITE_RE.search(text) and FILE_WRITE_RE.search(text) \
                and not ENVELOPE_RE.search(text):
            m = FILE_WRITE_RE.search(text)
            line_no = text[: m.start()].count("\n") + 1
            findings.append({
                "check": "bare-json-state", "node": "N32", "file": rel,
                "line": line_no,
                "rule": "N32 R: bare JSON state — durable state files carry the estate.data envelope (fmt/ver/kind)"})
    for path in find_files(root, (".sh", ".py")):
        text = read(path)
        rel = os.path.relpath(path, root)
        if DETACH_RE.search(text) and not MARKER_RE.search(text):
            m = DETACH_RE.search(text)
            line_no = text[: m.start()].count("\n") + 1
            findings.append({
                "check": "detached-no-marker", "node": "N08/N28", "file": rel,
                "line": line_no,
                "rule": "N08/N28 (inc-setsid-relative-cd): detached work ends with a DONE/EXIT marker the caller checks — liveness is an artifact, not a process list"})
    return findings


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", action="append", required=True,
                    help="repo root to audit (repeatable)")
    ap.add_argument("--json", dest="as_json", action="store_true")
    args = ap.parse_args()
    report: dict[str, list[dict]] = {}
    for repo in args.repo:
        report[os.path.basename(repo.rstrip("/"))] = audit_repo(repo)
    if args.as_json:
        print(json.dumps(report, indent=1))
    else:
        total = 0
        for repo, findings in report.items():
            total += len(findings)
            print(f"== {repo}: {len(findings)} finding(s)")
            for f in findings[:6]:
                print(f"  {f['node']:7} {f['check']:18} {f['file']}:{f['line']}")
            if len(findings) > 6:
                print(f"  ... {len(findings) - 6} more")
        print(f"audit: {total} preventive finding(s) — proposals, not failures (EP-8)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

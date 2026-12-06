"""The pick / correction log: a markdown table that grows with every correction."""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional

HEADER = (
    "# PICK-LOG\n\n"
    "One row per correction. Each row needs a reason. A row without a reason teaches nothing.\n"
    "Status: Open, Candidate (the same correction seen at least twice), Promoted (written to the taste file), Dropped.\n\n"
    "| # | Date | Before | After | What was wrong | Rule proposed | Status |\n"
    "|---|------|--------|-------|----------------|---------------|--------|\n"
)
STOP = set(
    "a an the and or of to in on at for with is are be it its this that as by from your you "
    "keep use make put add always never only every each one more less too very".split()
)


def _cell(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").replace("|", "/")).strip() or "-"


def tokens(text: str) -> set:
    return {w[:-1] if w.endswith("s") and len(w) > 3 else w for w in re.findall(r"[a-z]+", text.lower()) if w not in STOP and len(w) > 2}


def similarity(a: str, b: str) -> float:
    ta, tb = tokens(a), tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def read_rows(path: Path) -> List[Dict[str, str]]:
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 7 or not cells[0].isdigit():
            continue
        rows.append(dict(zip(["n", "date", "before", "after", "wrong", "rule", "status"], cells)))
    return rows


def times_seen(rows: List[Dict[str, str]], probes: List[str], threshold: float = 0.5) -> int:
    """How many earlier corrections describe the same thing (word overlap on rule or note)."""
    seen_keys = set()
    for r in rows:
        best = max(
            (max(similarity(t, r["rule"]), similarity(t, r["wrong"])) for t in probes), default=0.0
        )
        if best >= threshold:
            # rows from one learn run share before/after/note: count that correction once
            seen_keys.add((r["date"], r["before"], r["after"], r["wrong"]))
    return len(seen_keys)


def append_row(
    path: Path,
    before: str,
    after: str,
    wrong: str,
    rule: str,
    status: str,
    today: Optional[str] = None,
) -> int:
    rows = read_rows(path)
    n = (int(rows[-1]["n"]) + 1) if rows else 1
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(HEADER, encoding="utf-8")
    text = path.read_text(encoding="utf-8")
    if not text.endswith("\n"):
        text += "\n"
    row = f"| {n} | {today or date.today().isoformat()} | {_cell(before)[:120]} | {_cell(after)[:120]} | {_cell(wrong)[:160]} | {_cell(rule)[:160]} | {_cell(status)} |\n"
    path.write_text(text + row, encoding="utf-8")
    return n

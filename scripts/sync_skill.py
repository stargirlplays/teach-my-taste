#!/usr/bin/env python3
"""Copy the shared reference files into skill/unslop-my-image-prompt/references/.

targets/, templates/, docs/METHOD.md, docs/SLOP-DEFAULTS.md and docs/COMMON-SLOP.md live at the repo root. A skill folder has to be self-contained so a plain
copy into an agent's skills folder works, so it carries its own copies in references/. Run this after editing any of them. A test fails if
the copies drift.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REFS = ROOT / "skill" / "unslop-my-image-prompt" / "references"


def mapping():
    pairs = [
        (ROOT / "templates" / "TASTE-TEMPLATE.md", REFS / "TASTE-TEMPLATE.md"),
        (ROOT / "templates" / "PICK-LOG-TEMPLATE.md", REFS / "PICK-LOG-TEMPLATE.md"),
        (ROOT / "docs" / "METHOD.md", REFS / "METHOD.md"),
        (ROOT / "docs" / "SLOP-DEFAULTS.md", REFS / "SLOP-DEFAULTS.md"),
        (ROOT / "docs" / "COMMON-SLOP.md", REFS / "COMMON-SLOP.md"),
    ]
    for src in sorted((ROOT / "targets").glob("*.md")):
        pairs.append((src, REFS / "targets" / src.name))
    return pairs


def main(check_only: bool = False) -> int:
    drift = []
    expected = set()
    for src, dst in mapping():
        expected.add(dst)
        if not dst.exists() or dst.read_bytes() != src.read_bytes():
            drift.append(dst.relative_to(ROOT))
            if not check_only:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)
    for stale in (REFS / "targets").glob("*.md") if (REFS / "targets").exists() else []:
        if stale not in expected:
            drift.append(stale.relative_to(ROOT))
            if not check_only:
                stale.unlink()
    for d in drift:
        print(("out of sync: " if check_only else "updated: ") + str(d))
    return 1 if (check_only and drift) else 0


if __name__ == "__main__":
    sys.exit(main(check_only="--check" in sys.argv))

"""Read, query and edit a markdown taste file.

A taste file is plain markdown. Sections are `## N. Title` headings. Rules are
bullet lines. HTML comments are guidance for the human and are never sent to
the model.
"""
from __future__ import annotations

import difflib
import re
from datetime import date
from typing import Dict, List, Optional, Tuple

COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
HEADING_RE = re.compile(r"^##\s+(.*)$")
PLACEHOLDER_RE = re.compile(r"<[^>]*fill[^>]*>|\[TBD[^\]]*\]", re.I)

UNSORTED = "Unsorted (move these)"


def strip_comments(text: str) -> str:
    return COMMENT_RE.sub("", text)


def clean_for_model(text: str) -> str:
    """Remove comments and unfilled placeholder bullets."""
    out = []
    for line in strip_comments(text).splitlines():
        if line.lstrip().startswith("-") and PLACEHOLDER_RE.search(line):
            continue
        out.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip() + "\n"


def _norm_title(title: str) -> str:
    return re.sub(r"[^a-z ]", "", re.sub(r"^\d+[.)]?\s*", "", title.lower())).strip()


def sections(text: str) -> List[Tuple[str, int, int]]:
    """Return (title, first_line, end_line) for each `##` section. end is exclusive."""
    lines = text.splitlines()
    heads = [(i, HEADING_RE.match(l).group(1).strip()) for i, l in enumerate(lines) if HEADING_RE.match(l)]
    out = []
    for n, (i, title) in enumerate(heads):
        end = heads[n + 1][0] if n + 1 < len(heads) else len(lines)
        out.append((title, i, end))
    return out


def find_section(text: str, wanted: str) -> Optional[Tuple[str, int, int]]:
    w = _norm_title(wanted)
    if not w:
        return None
    secs = sections(text)
    for s in secs:  # exact
        if _norm_title(s[0]) == w:
            return s
    for s in secs:  # loose
        t = _norm_title(s[0])
        if w in t or t in w:
            return s
    return None


def leave_out_items(text: str) -> List[str]:
    """Bullet items under the section whose title contains 'leave out'."""
    items: List[str] = []
    lines = strip_comments(text).splitlines()
    inside = False
    for line in lines:
        m = HEADING_RE.match(line)
        if m:
            inside = "leave out" in m.group(1).lower()
            continue
        if inside and line.lstrip().startswith("-"):
            item = line.lstrip()[1:].strip()
            if not item or PLACEHOLDER_RE.search(item):
                continue
            item = re.sub(r"\*\*", "", item)
            item = item.split(" (")[0].split(":")[0].strip()
            if item:
                items.append(item)
    return items


def fill_status(text: str) -> Dict[str, int]:
    body = strip_comments(text)
    bullets = [l for l in body.splitlines() if l.lstrip().startswith("-")]
    placeholders = [l for l in bullets if PLACEHOLDER_RE.search(l)]
    return {"rules": len(bullets) - len(placeholders), "placeholders": len(placeholders)}


# ---- editing ----
def _bullet(rule: str) -> str:
    rule = rule.strip()
    return rule if rule.startswith("-") else f"- {rule}"


def _note(why: str, words: str, inferred: bool, today: str) -> str:
    bits = []
    if words:
        bits.append(f'you said: "{words.strip()}"')
    if why:
        bits.append(("why (inferred, confirm): " if inferred else "why: ") + why.strip())
    inner = f"{today} " + "; ".join(bits) if bits else today
    return f"  <!-- {inner.replace('-->', '')} -->"


def apply_proposals(text: str, proposals: List[dict], today: Optional[str] = None):
    """Apply add / change / remove proposals. Returns (new_text, applied, skipped)."""
    today = today or date.today().isoformat()
    lines = text.splitlines()
    applied, skipped = [], []
    for p in proposals:
        action = (p.get("action") or "").lower()
        new, old = (p.get("new") or "").strip(), (p.get("old") or "").strip()
        note = _note(p.get("why", ""), p.get("user_words", ""), bool(p.get("inferred_why")), today)
        if action == "add" and new:
            sec = find_section("\n".join(lines), p.get("section", ""))
            if sec is None:
                sec = find_section("\n".join(lines), UNSORTED)
                if sec is None:
                    lines += ["", f"## {UNSORTED}"]
                    sec = find_section("\n".join(lines), UNSORTED)
            _, _, end = sec
            insert_at = end
            while insert_at > 0 and not lines[insert_at - 1].strip():
                insert_at -= 1
            lines[insert_at:insert_at] = [_bullet(new), note]
            applied.append(p)
        elif action in ("change", "remove") and old:
            idx = _find_bullet(lines, old)
            if idx is None:
                skipped.append({**p, "reason": "old rule text not found in file"})
                continue
            has_note = idx + 1 < len(lines) and lines[idx + 1].strip().startswith("<!--")
            span = 2 if has_note else 1
            if action == "change" and new:
                lines[idx : idx + span] = [_bullet(new), note]
            else:
                del lines[idx : idx + span]
            applied.append(p)
        else:
            skipped.append({**p, "reason": "missing action or text"})
    return "\n".join(lines).rstrip("\n") + "\n", applied, skipped


def _find_bullet(lines: List[str], old: str) -> Optional[int]:
    target = old.lstrip("- ").strip().lower()
    for i, l in enumerate(lines):
        if l.lstrip().startswith("-") and l.lstrip()[1:].strip().lower() == target:
            return i
    for i, l in enumerate(lines):  # loose: containment
        if l.lstrip().startswith("-") and target and target in l.lower():
            return i
    return None


def unified_diff(old: str, new: str, name: str = "taste.md") -> str:
    return "".join(
        difflib.unified_diff(
            old.splitlines(keepends=True),
            new.splitlines(keepends=True),
            fromfile=f"a/{name}",
            tofile=f"b/{name}",
        )
    )

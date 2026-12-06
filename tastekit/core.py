"""The two engines: check and learn. Pure functions plus a client; no printing here."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import picklog, prompts, targets as targets_mod, tastefile
from .client import GrokClient
from .lint import lint_prompt

DEFAULT_PASS_LINE = 35  # out of 50 across five dimensions
MIN_DIMENSION = 5


class ModelOutputError(ValueError):
    pass


def parse_json(text: str) -> Dict[str, Any]:
    """Parse a JSON object from model output, tolerating code fences and stray prose."""
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start < 0 or end <= start:
            raise ModelOutputError(f"Model did not return JSON: {text[:200]}")
        try:
            value = json.loads(text[start : end + 1])
        except json.JSONDecodeError as exc:
            raise ModelOutputError(f"Model returned invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ModelOutputError("Model JSON was not an object")
    return value


# ---------------- check ----------------
def build_check_user(prompt: str, taste_text: str, lint: Dict[str, Any], target=None) -> str:
    findings = lint["findings"]
    lint_text = "\n".join(f"- {f['kind']}: {f['detail']}" for f in findings) or "- none"
    target_line = f"TARGET MODEL: {target.label}\n\n" if target is not None else ""
    return (
        f"{target_line}TASTE FILE\n----------\n{tastefile.clean_for_model(taste_text)}\n"
        f"PROMPT TO CHECK\n---------------\n{prompt.strip()}\n\n"
        f"LOCAL CHECK FINDINGS (facts found by code; treat as true)\n{lint_text}\n"
    )


def score_report(scores: Dict[str, Any], pass_line: int = DEFAULT_PASS_LINE) -> Dict[str, Any]:
    """Compute totals ourselves; never trust the model's arithmetic."""
    rows, total = [], 0
    for dim in prompts.DIMENSIONS:
        item = scores.get(dim) or {}
        try:
            val = max(1, min(10, int(item.get("score"))))
        except (TypeError, ValueError):
            val = 1
        rows.append({"dimension": dim, "score": val, "note": str(item.get("note", ""))})
        total += val
    low = [r["dimension"] for r in rows if r["score"] < MIN_DIMENSION]
    max_total = 10 * len(rows)
    return {
        "rows": rows,
        "total": total,
        "max": max_total,
        "pass_line": pass_line,
        "low_dimensions": low,
        "passed": total >= pass_line and not low,
    }


def run_check(
    client: GrokClient, prompt: str, taste_text: str, pass_line: int = DEFAULT_PASS_LINE, target=None
) -> Dict[str, Any]:
    lint = lint_prompt(prompt, taste_text, target)
    raw = client.chat(prompts.check_system(target), build_check_user(prompt, taste_text, lint, target))
    data = parse_json(raw)
    rewritten = str(data.get("rewritten_prompt", "")).strip()
    if target is not None and target.params == "suffix" and rewritten:
        rewritten = targets_mod.normalize_params(rewritten, prompt)
    return {
        "target": target.name if target is not None else None,
        "report": score_report(data.get("scores") or {}, pass_line),
        "broken_rules": [b for b in (data.get("broken_rules") or []) if isinstance(b, dict)],
        "local_findings": lint["findings"],
        "rewritten_prompt": rewritten,
        "rewrite_findings": lint_prompt(rewritten, taste_text, target)["findings"] if rewritten else [],
    }


# ---------------- learn ----------------
def build_learn_user(before: str, after: str, note: str, taste_text: str) -> str:
    parts = [f"TASTE FILE\n----------\n{tastefile.clean_for_model(taste_text)}"]
    if before:
        parts.append(f"BEFORE (what the tool or assistant produced)\n{before.strip()}")
    if after:
        parts.append(f"AFTER (what the creator changed it to)\n{after.strip()}")
    if note:
        parts.append(f"CREATOR NOTE (what was wrong, in their words)\n{note.strip()}")
    return "\n\n".join(parts) + "\n"


def run_learn(
    client: GrokClient, before: str, after: str, note: str, taste_text: str, target=None
) -> Dict[str, Any]:
    raw = client.chat(prompts.learn_system(target), build_learn_user(before, after, note, taste_text))
    data = parse_json(raw)
    proposals = [p for p in (data.get("proposals") or []) if isinstance(p, dict)]
    return {"proposals": proposals, "skipped": [s for s in (data.get("skipped") or []) if isinstance(s, dict)]}


def annotate_repeats(proposals: List[dict], note: str, log_path: Path) -> List[dict]:
    """Mark each proposal with how many times the same correction has been seen, counting this one."""
    rows = picklog.read_rows(log_path)
    out = []
    for p in proposals:
        probes = [t for t in (p.get("new"), p.get("user_words"), note) if t]
        seen = picklog.times_seen(rows, probes) + 1
        out.append({**p, "times_seen": seen, "candidate": seen >= 2})
    return out

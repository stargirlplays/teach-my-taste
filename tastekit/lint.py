"""Local checks that need no API. A check that runs every time beats a sentence the model may skip."""
from __future__ import annotations

import re
from typing import Dict, List

from . import targets as targets_mod
from .tastefile import leave_out_items

NEGATIVE_RE = re.compile(
    r"\b(no|not|never|without|avoid|don'?t|doesn'?t|isn'?t|aren'?t|can'?t|won'?t|"
    r"instead of|rather than|free of|none|nothing|nor)\b",
    re.I,
)
EITHER_OR_RE = re.compile(r"\b(or|and/or|either|maybe|perhaps)\b", re.I)
VAGUE_COLOR_RE = re.compile(r"\b(pink|blue|green|red|yellow|purple|orange|brown|gray|grey)\b", re.I)
SHADE_WORDS = re.compile(
    r"(sea[- ]?glass|terracotta|mustard|oatmeal|bubblegum|powder|cherry|mint|lilac|chrome|gold|"
    r"cream|navy|teal|coral|peach|sage|rust|olive|butter|lemon|cobalt|emerald|ivory|sand|"
    r"salmon|blush|lavender|turquoise|silver|bronze)",
    re.I,
)
STORY_RE = re.compile(r"\b(because|so that|in order to|as if|reminds|evokes?|vibes?|feels? like|mood of)\b", re.I)


def _sentences(prompt: str) -> List[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", prompt.strip()) if s.strip()]


def _stem(word: str) -> str:
    return word[:-1] if word.endswith("s") and len(word) > 3 else word


def _norm(text: str) -> str:
    words = re.findall(r"[a-z0-9']+", text.lower())
    return " " + " ".join(_stem(w) for w in words) + " "


def lint_prompt(prompt: str, taste_text: str = "", target=None) -> Dict[str, object]:
    """Return {"findings": [{"kind","detail"}], "word_count": n, "sentence_count": n}.

    `target` is a tastekit.targets.Target or None. With a target, trailing --parameters are
    separated from the description before the checks run, and target rules are added.
    """
    findings: List[Dict[str, str]] = []
    if target is not None:
        body, params, misplaced = targets_mod.split_params(prompt)
        if params and target.params == "none":
            findings.append(
                {
                    "kind": "param-syntax",
                    "detail": f'"{params[0]}" is parameter syntax. {target.label} does not read it; set it in the tool.',
                }
            )
        if params and target.params == "suffix" and misplaced:
            findings.append(
                {
                    "kind": "param-placement",
                    "detail": f"parameters ({' '.join(params)}) must come last, after all description text",
                }
            )
        if target.warm_words == "flag":
            m = targets_mod.WARM_RE.search(body)
            if m:
                findings.append(
                    {
                        "kind": "warm-cast",
                        "detail": f'"{m.group(0)}" can cast yellow {"in some image models" if target.name == "generic" else "on " + target.label}; describe the visible effect of the light',
                    }
                )
        prompt = body
    for s in _sentences(prompt):
        m = NEGATIVE_RE.search(s)
        if m:
            findings.append({"kind": "negative", "detail": f'"{m.group(0)}" in: {s}'})
        m = EITHER_OR_RE.search(s)
        if m:
            findings.append({"kind": "either-or", "detail": f'"{m.group(0)}" in: {s}'})
        m = STORY_RE.search(s)
        if m:
            findings.append({"kind": "story-or-reason", "detail": f'"{m.group(0)}" in: {s}'})
    if VAGUE_COLOR_RE.search(prompt):
        for m in VAGUE_COLOR_RE.finditer(prompt):
            # bare color word with no shade word just before it
            before = prompt[max(0, m.start() - 20) : m.start()]
            if not SHADE_WORDS.search(before):
                findings.append({"kind": "unnamed-shade", "detail": f'"{m.group(0)}" has no exact shade name'})
                break
    haystack = _norm(prompt)
    for item in leave_out_items(taste_text):
        needle = _norm(item)
        if len(needle.strip()) > 2 and needle in haystack:
            findings.append({"kind": "leave-out-item", "detail": f'"{item}" is on the leave-out list'})
    words = re.findall(r"\S+", prompt)
    sentences = _sentences(prompt)
    if len(words) > 140:
        findings.append({"kind": "too-long", "detail": f"{len(words)} words; aim for 50 to 100"})
    phrase_style = target is not None and target.phrases
    long_ones = [] if phrase_style else [s for s in sentences if len(s.split()) > 28]
    for s in long_ones[:2]:
        findings.append({"kind": "multi-fact-sentence", "detail": f"{len(s.split())} words in one sentence: {s[:80]}..."})
    return {"findings": findings, "word_count": len(words), "sentence_count": len(sentences)}

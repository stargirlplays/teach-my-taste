"""Target image models. Each profile is a markdown file in targets/, shared by the CLI and the skill.

A profile has a `## Settings` section of `- key: value` bullets:
  label       display name
  params      none | suffix   (suffix: the model has --flags that belong at the end)
  warm-words  flag | ok       (flag: "warm glow" style light wording is reported)
  length      words range for the rewrite, e.g. 50-100 words
  phrases     ok | no         (ok: comma-separated phrases are the normal form, so long sentences are not reported)
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

TARGETS_DIR = Path(__file__).resolve().parent.parent / "targets"
DEFAULT_TARGET = "generic"
# Order shown in `tastekit targets` and in the README table. Files not listed here sort last.
DISPLAY_ORDER = [
    "generic",
    "gpt-image",
    "nano-banana",
    "firefly",
    "seedream",
    "midjourney",
    "flux",
    "ideogram",
    "grok-imagine",
]


class UnknownTarget(ValueError):
    pass


@dataclass(frozen=True)
class Target:
    name: str
    label: str
    params: str  # "none" or "suffix"
    warm_words: str  # "flag" or "ok"
    length: str
    phrases: bool
    text: str  # profile text sent to the model (Sources section removed)
    path: Path


def _section(text: str, title: str) -> str:
    m = re.search(rf"^##\s+{re.escape(title)}\s*$(.*?)(?=^##\s|\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


def _settings(text: str) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for line in _section(text, "Settings").splitlines():
        m = re.match(r"^\s*-\s*([a-z-]+)\s*:\s*(.+?)\s*$", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def _model_text(text: str) -> str:
    """The profile as the model should see it: no Sources list and no unverified notes."""
    kept = []
    skip = False
    for line in text.splitlines():
        m = re.match(r"^##\s+(.*)$", line)
        if m:
            skip = m.group(1).strip().lower() in ("sources", "unverified", "settings")
        if not skip:
            kept.append(re.sub(r"\s*\[(?:\d+|TBD[^\]]*)\]", "", line))
    return "\n".join(kept).strip() + "\n"


def available() -> List[str]:
    names = [p.stem for p in TARGETS_DIR.glob("*.md")]
    rank = {n: i for i, n in enumerate(DISPLAY_ORDER)}
    return sorted(names, key=lambda n: (rank.get(n, len(rank)), n))


def load_target(name: Optional[str] = None) -> Target:
    name = (name or DEFAULT_TARGET).strip().lower()
    path = TARGETS_DIR / f"{name}.md"
    if not re.fullmatch(r"[a-z0-9-]+", name) or not path.is_file():
        raise UnknownTarget(f"Unknown target '{name}'. Choose one of: {', '.join(available())}.")
    text = path.read_text(encoding="utf-8")
    s = _settings(text)
    params = s.get("params", "none").lower()
    warm = s.get("warm-words", "flag").lower()
    return Target(
        name=name,
        label=s.get("label", name),
        params=params if params in ("none", "suffix") else "none",
        warm_words=warm if warm in ("flag", "ok") else "flag",
        length=s.get("length", "50-100 words"),
        phrases=s.get("phrases", "no").lower() == "ok",
        text=_model_text(text),
        path=path,
    )


TARGET_LINE_RE = re.compile(r"^[-*\s]*target\s*:\s*([A-Za-z0-9][A-Za-z0-9-]*)\s*$", re.I | re.M)


def declared_target(taste_text: str) -> Optional[str]:
    """Return the `Target: name` line of a taste file, ignoring comments and unfilled placeholders."""
    body = re.sub(r"<!--.*?-->", "", taste_text, flags=re.S)
    m = TARGET_LINE_RE.search(body)
    return m.group(1).lower() if m else None


# ---------------- Midjourney-style trailing parameters ----------------
_ONE_VALUE = {
    "ar", "aspect", "s", "stylize", "c", "chaos", "w", "weird", "q", "quality", "v", "version",
    "sw", "sv", "seed", "style", "iw", "r", "repeat", "ow", "stop", "bs", "motion",
}
_MANY_VALUES = {"sref", "no", "p", "profile", "oref", "cref"}
_PARAM_START = re.compile(r"^--[A-Za-z][A-Za-z0-9-]*$")


def split_params(prompt: str) -> Tuple[str, List[str], bool]:
    """Split a prompt into (description, parameters, misplaced).

    misplaced is True when description text appears after the first parameter.
    """
    tokens = prompt.split()
    body: List[str] = []
    params: List[str] = []
    misplaced = False
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if _PARAM_START.match(tok):
            name = tok[2:].lower()
            group = [tok]
            i += 1
            if name in _ONE_VALUE:
                if i < len(tokens) and not tokens[i].startswith("--"):
                    group.append(tokens[i])
                    i += 1
            elif name in _MANY_VALUES:
                while i < len(tokens) and not tokens[i].startswith("--"):
                    group.append(tokens[i])
                    i += 1
            elif name == "niji":
                if i < len(tokens) and tokens[i].isdigit():
                    group.append(tokens[i])
                    i += 1
            params.append(" ".join(group))
        else:
            if params:
                misplaced = True
            body.append(tok)
            i += 1
    return " ".join(body), params, misplaced


def param_name(param: str) -> str:
    return param.split()[0][2:].lower()


def normalize_params(rewritten: str, original: str) -> str:
    """Put parameters last. The user's own parameters win and keep their order."""
    body, new_params, _ = split_params(rewritten)
    _, own, _ = split_params(original)
    own_names = {param_name(p) for p in own}
    final = own + [p for p in new_params if param_name(p) not in own_names]
    return " ".join([body] + final).strip() if final else rewritten.strip()


WARM_RE = re.compile(
    r"\b(warm[- ](?:glow|tungsten|light(?:ing)?)|tungsten|golden[- ]hour|golden[- ]glow|glow)\b",
    re.I,
)

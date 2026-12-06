"""Command line: tastekit init | targets | lint | check | learn | imagine"""
from __future__ import annotations

import argparse
import base64
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from . import __version__, core, picklog, targets, tastefile
from .client import ApiError, GrokClient, MissingKey
from .lint import lint_prompt

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "TASTE-TEMPLATE.md"


def _text_arg(value: Optional[str]) -> str:
    """A string, a path written as @file, or - for stdin."""
    if not value:
        return ""
    if value == "-":
        return sys.stdin.read()
    if value.startswith("@"):
        return Path(value[1:]).read_text(encoding="utf-8")
    return value


def _read_taste(path: str) -> str:
    p = Path(path)
    if not p.exists():
        raise SystemExit(f"Taste file not found: {path}. Make one with: tastekit init")
    return p.read_text(encoding="utf-8")


def _target(args, taste_text: str = "", fallback: str = targets.DEFAULT_TARGET, use_taste: bool = True):
    """--target wins, then the taste file's `Target:` line, then the fallback."""
    name = getattr(args, "target", None) or (targets.declared_target(taste_text) if use_taste else None) or fallback
    return targets.load_target(name)


def _client(args) -> GrokClient:
    return GrokClient(model=args.model, base_url=args.base_url, image_model=getattr(args, "image_model", None))


def _show_request(req: dict) -> None:
    shown = {
        "method": req["method"],
        "url": req["url"],
        "headers": {"Authorization": "Bearer ***", "Content-Type": "application/json"},
        "body": req["json"],
    }
    print("DRY RUN: nothing was sent. This is the exact request that would go out:\n")
    print(json.dumps(shown, indent=2, ensure_ascii=False))


def _print_findings(title: str, findings: List[dict]) -> None:
    print(title)
    if not findings:
        print("  none")
    for f in findings:
        print(f"  - [{f['kind']}] {f['detail']}")


# ---------- commands ----------
def cmd_init(args) -> int:
    dest = Path(args.out)
    if dest.exists() and not args.force:
        print(f"{dest} already exists. Use --force to overwrite.", file=sys.stderr)
        return 2
    if not TEMPLATE.exists():
        print("Template not found. Run from a clone of the repo.", file=sys.stderr)
        return 2
    shutil.copyfile(TEMPLATE, dest)
    print(f"Wrote {dest}. Fill in the sections, then: tastekit check \"your prompt\" --taste {dest}")
    return 0


def cmd_targets(args) -> int:
    for name in targets.available():
        t = targets.load_target(name)
        mark = " (default)" if name == targets.DEFAULT_TARGET else ""
        print(f"  {name:<13} {t.label}{mark}")
    return 0


def cmd_lint(args) -> int:
    prompt = _text_arg(args.prompt)
    taste = _read_taste(args.taste) if args.taste else ""
    target = _target(args, taste)
    res = lint_prompt(prompt, taste, target)
    print(f"Target: {target.label}")
    print(f"{res['word_count']} words, {res['sentence_count']} sentences")
    _print_findings("Local findings:", res["findings"])
    return 1 if res["findings"] else 0


def cmd_check(args) -> int:
    prompt = _text_arg(args.prompt).strip()
    if not prompt:
        print("Give a prompt, @file, or - for stdin.", file=sys.stderr)
        return 2
    taste = _read_taste(args.taste)
    target = _target(args, taste)
    client = _client(args)
    if args.dry_run:
        lint = lint_prompt(prompt, taste, target)
        print(f"Target: {target.label}")
        _print_findings("Local findings (computed offline):", lint["findings"])
        print()
        _show_request(
            client.chat_request(core.prompts.check_system(target), core.build_check_user(prompt, taste, lint, target))
        )
        return 0
    result = core.run_check(client, prompt, taste, args.pass_line, target)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result["report"]["passed"] else 1
    rep = result["report"]
    print(f"TARGET  {target.label}\n")
    print("SCORES")
    for r in rep["rows"]:
        print(f"  {r['dimension']:<13} {r['score']:>2}/10  {r['note']}")
    verdict = "PASS" if rep["passed"] else "FAIL"
    extra = f" (below {core.MIN_DIMENSION}: {', '.join(rep['low_dimensions'])})" if rep["low_dimensions"] else ""
    print(f"  total {rep['total']}/{rep['max']}, pass line {rep['pass_line']}: {verdict}{extra}\n")
    print("RULES BROKEN")
    if not result["broken_rules"]:
        print("  none")
    for b in result["broken_rules"]:
        print(f"  - {b.get('rule', '?')}: {b.get('why', '')}")
    print()
    _print_findings("LOCAL CHECK FINDINGS (code, not the model)", result["local_findings"])
    print("\nREWRITTEN PROMPT")
    print(result["rewritten_prompt"])
    if result["rewrite_findings"]:
        print()
        _print_findings("WARNING: the rewrite still trips local checks", result["rewrite_findings"])
    return 0 if rep["passed"] else 1


def cmd_learn(args) -> int:
    before, after, note = _text_arg(args.before), _text_arg(args.after), _text_arg(args.note)
    if not (before or after or note):
        print("Give at least one of --before, --after, --note.", file=sys.stderr)
        return 2
    if bool(before) != bool(after) and not note:
        print("--before and --after go together, or add --note.", file=sys.stderr)
        return 2
    taste_path = Path(args.taste)
    taste = _read_taste(args.taste)
    target = _target(args, taste)
    log_path = Path(args.log) if args.log else taste_path.parent / "PICK-LOG.md"
    client = _client(args)
    if args.dry_run:
        _show_request(
            client.chat_request(core.prompts.learn_system(target), core.build_learn_user(before, after, note, taste))
        )
        print(f"\nWould log to: {log_path}\nWould write taste file: {'yes (--apply)' if args.apply else 'no (no --apply)'}")
        return 0
    result = core.run_learn(client, before, after, note, taste, target)
    proposals = core.annotate_repeats(result["proposals"], note, log_path)
    new_text, applied, skipped = tastefile.apply_proposals(taste, proposals)

    print("PROPOSED CHANGES")
    if not proposals:
        print("  none")
    for i, p in enumerate(proposals, 1):
        flag = f"  [CANDIDATE RULE: seen {p['times_seen']}x]" if p["candidate"] else ""
        print(f"  {i}. {p.get('action', '?').upper()} in {p.get('section', '?')}{flag}")
        if p.get("old"):
            print(f"       old: {p['old']}")
        if p.get("new"):
            print(f"       new: {p['new']}")
        why = p.get("why", "")
        print(f"       why{' (inferred, confirm)' if p.get('inferred_why') else ''}: {why}")
        print(f"       you said: {p.get('user_words', '')}")
    if result["skipped"]:
        print("\nSKIPPED")
        for s in result["skipped"]:
            print(f"  - {s.get('what', '?')}: {s.get('why', '')}")
    if skipped:
        print("\nCOULD NOT APPLY (old rule text not found)")
        for s in skipped:
            print(f"  - {s.get('old') or s.get('new')}: {s.get('reason')}")
    diff = tastefile.unified_diff(taste, new_text, taste_path.name)
    print("\nDIFF")
    print(diff or "  (no change)")

    wrote = False
    if args.apply and diff:
        taste_path.write_text(new_text, encoding="utf-8")
        wrote = True
    if not args.no_log:
        applied_ids = {id(p) for p in applied}
        if not proposals:
            picklog.append_row(log_path, before, after, note, "-", "No rule")
        for p in proposals:
            status = "Promoted" if wrote and id(p) in applied_ids else ("Candidate" if p["candidate"] else "Open")
            picklog.append_row(log_path, before, after, note or p.get("user_words", ""), p.get("new") or p.get("old") or "-", status)
        print(f"\nLogged to {log_path}")
    print("Taste file updated." if wrote else "Taste file NOT changed. Re-run with --apply to write these changes.")
    return 0


def cmd_imagine(args) -> int:
    prompt = _text_arg(args.prompt).strip()
    if not prompt:
        print("Give a prompt, @file, or - for stdin.", file=sys.stderr)
        return 2
    client = _client(args)
    if args.taste and not args.raw:
        taste = _read_taste(args.taste)
        # imagine always sends to Grok Imagine, so it uses that profile unless --target says otherwise.
        target = _target(args, taste, fallback="grok-imagine", use_taste=False)
        if args.dry_run:
            lint = lint_prompt(prompt, taste, target)
            print("Step 1 of 2: the check request (the image prompt will be the rewrite it returns)\n")
            _show_request(
                client.chat_request(core.prompts.check_system(target), core.build_check_user(prompt, taste, lint, target))
            )
            print("\nStep 2 of 2: the image request\n")
            _show_request(client.image_request("<rewritten prompt from step 1>", args.aspect_ratio))
            return 0
        result = core.run_check(client, prompt, taste, target=target)
        prompt = result["rewritten_prompt"] or prompt
        print(f"Using rewritten prompt ({result['report']['total']}/{result['report']['max']} before rewrite):\n{prompt}\n")
    elif args.dry_run:
        _show_request(client.image_request(prompt, args.aspect_ratio))
        return 0
    item = client.image(prompt, args.aspect_ratio)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    if item.get("b64_json"):
        data, ext = base64.b64decode(item["b64_json"]), "png"
    elif item.get("url"):
        data = client.download(item["url"])
        ext = "jpg" if ".jpg" in item["url"].lower() or ".jpeg" in item["url"].lower() else "png"
    else:
        print("The image response had no url or b64_json.", file=sys.stderr)
        return 1
    dest = out_dir / f"teach-my-taste-{stamp}.{ext}"
    dest.write_bytes(data)
    (out_dir / f"teach-my-taste-{stamp}.txt").write_text(prompt + "\n", encoding="utf-8")
    print(f"Saved {dest}")
    return 0


# ---------- parser ----------
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="tastekit", description="Check image prompts against your taste file and rewrite them for any image model. Grok (xAI API) is the judge.")
    p.add_argument("--version", action="version", version=f"teach-my-taste {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp, taste_required=True):
        sp.add_argument("--taste", required=taste_required, help="path to your taste file")
        sp.add_argument("--model", help="chat model id (default grok-4.7, or env TASTEKIT_MODEL)")
        sp.add_argument("--base-url", help="API base URL (default https://api.x.ai/v1, or env XAI_BASE_URL)")
        sp.add_argument("--dry-run", action="store_true", help="show the exact request; send nothing, write nothing")
        sp.add_argument("--target", help="image model to write for (see `tastekit targets`; default: the taste file's Target line, else generic)")

    sp = sub.add_parser("init", help="copy the blank taste-file template")
    sp.add_argument("--out", default="my-taste.md")
    sp.add_argument("--force", action="store_true")
    sp.set_defaults(fn=cmd_init)

    sp = sub.add_parser("targets", help="list the image models with a profile")
    sp.set_defaults(fn=cmd_targets)

    sp = sub.add_parser("lint", help="offline checks only: negatives, leave-out items, either-or, long sentences")
    sp.add_argument("prompt", help="prompt text, @file, or - for stdin")
    sp.add_argument("--taste", help="taste file (adds the leave-out list check)")
    sp.add_argument("--target", help="image model to write for (see `tastekit targets`)")
    sp.set_defaults(fn=cmd_lint)

    sp = sub.add_parser("check", help="score a prompt against a taste file and rewrite it")
    sp.add_argument("prompt", help="prompt text, @file, or - for stdin")
    common(sp)
    sp.add_argument("--pass-line", type=int, default=core.DEFAULT_PASS_LINE, help="pass mark out of 50 (default 35)")
    sp.add_argument("--json", action="store_true", help="print machine-readable JSON")
    sp.set_defaults(fn=cmd_check)

    sp = sub.add_parser("learn", help="turn a correction into proposed taste rules")
    common(sp)
    sp.add_argument("--before", help="the prompt that went wrong (text or @file)")
    sp.add_argument("--after", help="the prompt after you fixed it (text or @file)")
    sp.add_argument("--note", help="what was wrong, in your words")
    sp.add_argument("--log", help="pick log path (default: PICK-LOG.md beside the taste file)")
    sp.add_argument("--no-log", action="store_true", help="do not append to the pick log")
    sp.add_argument("--apply", action="store_true", help="write the proposed changes to the taste file")
    sp.set_defaults(fn=cmd_learn)

    sp = sub.add_parser("imagine", help="make a test image from a prompt (optionally checked and rewritten first)")
    sp.add_argument("prompt", help="prompt text, @file, or - for stdin")
    common(sp, taste_required=False)
    sp.add_argument("--raw", action="store_true", help="skip the check; send the prompt as written")
    sp.add_argument("--image-model", help="image model id (default grok-imagine-image-2.0, or env TASTEKIT_IMAGE_MODEL)")
    sp.add_argument("--aspect-ratio", help="optional, for example 3:4")
    sp.add_argument("--out", default="out", help="folder for the image")
    sp.set_defaults(fn=cmd_imagine)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.fn(args)
    except targets.UnknownTarget as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except MissingKey as exc:
        print(f"Error: {exc}\nTip: add --dry-run to see the request without a key.", file=sys.stderr)
        return 2
    except (ApiError, core.ModelOutputError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

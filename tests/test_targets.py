import contextlib
import io
import re
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tastekit import cli, core, prompts, targets
from tastekit.client import GrokClient
from tastekit.lint import lint_prompt
from tests.helpers import CHECK_REPLY, EXAMPLE, ROOT, TEMPLATE, FakeResponse, chat_payload  # noqa: F401

EXPECTED = ["generic", "gpt-image", "nano-banana", "firefly", "seedream", "midjourney", "flux", "ideogram", "grok-imagine"]


def kinds(res):
    return [f["kind"] for f in res["findings"]]


def run(argv, env=None):
    out, err = io.StringIO(), io.StringIO()
    with mock.patch.dict("os.environ", env or {}, clear=False), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(argv)
    return code, out.getvalue(), err.getvalue()


class ProfileFiles(unittest.TestCase):
    def test_every_expected_profile_exists_in_display_order(self):
        self.assertEqual(targets.available(), EXPECTED)

    def test_default_is_generic(self):
        self.assertEqual(targets.DEFAULT_TARGET, "generic")
        self.assertEqual(targets.load_target().name, "generic")

    def test_every_profile_loads_with_settings_and_sections(self):
        for name in EXPECTED:
            with self.subTest(name=name):
                t = targets.load_target(name)
                self.assertEqual(t.name, name)
                self.assertIn(t.params, ("none", "suffix"))
                self.assertIn(t.warm_words, ("flag", "ok"))
                raw = t.path.read_text()
                self.assertIn("## Wording rules", raw)
                self.assertIn("## How this target reads prompts", raw)
                self.assertIn("## Sources", raw)
                self.assertIn("Wording rules", t.text)

    def test_model_text_hides_sources_citations_and_tbd(self):
        for name in EXPECTED:
            t = targets.load_target(name)
            self.assertNotIn("## Sources", t.text)
            self.assertNotIn("## Unverified", t.text)
            self.assertNotIn("TBD", t.text)
            self.assertIsNone(re.search(r"\[\d+\]", t.text))

    def test_profiles_with_vendor_sources_cite_urls(self):
        for name in EXPECTED:
            if name == "generic":
                continue
            raw = targets.load_target(name).path.read_text()
            self.assertRegex(raw, r"https://", name)

    def test_only_midjourney_uses_parameter_suffix(self):
        suffix = [n for n in EXPECTED if targets.load_target(n).params == "suffix"]
        self.assertEqual(suffix, ["midjourney"])
        self.assertEqual(targets.load_target("midjourney").warm_words, "ok")

    def test_nano_banana_profile_favors_short_edits(self):
        t = targets.load_target("nano-banana")
        self.assertIn("change only", t.text)
        self.assertIn("Keep everything else exactly the same", t.text)

    def test_template_lists_every_target(self):
        text = TEMPLATE.read_text()
        for name in EXPECTED:
            self.assertIn(name, text)


class Loading(unittest.TestCase):
    def test_unknown_target_raises_and_lists_choices(self):
        with self.assertRaises(targets.UnknownTarget) as cm:
            targets.load_target("dalle-9")
        self.assertIn("Unknown target 'dalle-9'", str(cm.exception))
        self.assertIn("midjourney", str(cm.exception))

    def test_path_tricks_are_rejected(self):
        for bad in ("../README", "a/b", ""):
            if bad == "":
                self.assertEqual(targets.load_target(bad).name, "generic")
            else:
                with self.assertRaises(targets.UnknownTarget):
                    targets.load_target(bad)

    def test_declared_target_in_taste_file(self):
        self.assertEqual(targets.declared_target("## 0. Brief\n- Target: Midjourney\n"), "midjourney")
        self.assertEqual(targets.declared_target("target: flux"), "flux")

    def test_declared_target_ignores_comments_and_placeholders(self):
        self.assertIsNone(targets.declared_target(TEMPLATE.read_text()))
        self.assertIsNone(targets.declared_target("<!-- - Target: flux -->"))
        self.assertIsNone(targets.declared_target(EXAMPLE.read_text()))


class MidjourneyParams(unittest.TestCase):
    mj = targets.load_target("midjourney")

    def test_trailing_parameters_are_clean(self):
        res = lint_prompt("A terracotta bowl on cream linen, soft shadows --ar 3:4 --style raw --stylize 50", target=self.mj)
        self.assertEqual(res["findings"], [])

    def test_no_parameter_is_not_flagged_as_a_negative(self):
        res = lint_prompt("A still life of terracotta bowls --no fruit, apple, pear", target=self.mj)
        self.assertNotIn("negative", kinds(res))

    def test_parameter_before_text_is_flagged(self):
        res = lint_prompt("A bowl --ar 3:4 on a linen cloth", target=self.mj)
        self.assertIn("param-placement", kinds(res))

    def test_split_params_groups_values(self):
        body, params, misplaced = targets.split_params("A bowl --sref https://x.test/a.jpg --sw 50 --no fruit, pear")
        self.assertEqual(body, "A bowl")
        self.assertEqual(params, ["--sref https://x.test/a.jpg", "--sw 50", "--no fruit, pear"])
        self.assertFalse(misplaced)

    def test_normalize_moves_parameters_last_and_keeps_user_parameters(self):
        out = targets.normalize_params("A bowl --ar 1:1 on a cloth, soft light --no fruit", "A cup --ar 3:4 --style raw")
        self.assertEqual(out, "A bowl on a cloth, soft light --ar 3:4 --style raw --no fruit")

    def test_normalize_restores_dropped_parameters(self):
        out = targets.normalize_params("A bowl on a cloth.", "A cup --ar 3:4 --sref 1234")
        self.assertEqual(out, "A bowl on a cloth. --ar 3:4 --sref 1234")

    def test_normalize_leaves_prompts_without_parameters_alone(self):
        self.assertEqual(targets.normalize_params("A bowl on a cloth.", "A cup"), "A bowl on a cloth.")

    def test_non_midjourney_target_reports_parameter_syntax(self):
        res = lint_prompt("A bowl on a cloth --ar 3:4", target=targets.load_target("gpt-image"))
        self.assertIn("param-syntax", kinds(res))

    def test_run_check_puts_midjourney_parameters_at_the_end(self):
        reply = chat_payload_reply("A cream tablecloth --ar 1:1 on a round wooden table, soft overcast light.")
        client = GrokClient(api_key="k")
        with mock.patch.object(GrokClient, "chat", return_value=reply):
            res = core.run_check(client, "A table --ar 3:4 --style raw", EXAMPLE.read_text(), target=self.mj)
        self.assertEqual(res["rewritten_prompt"], "A cream tablecloth on a round wooden table, soft overcast light. --ar 3:4 --style raw")
        self.assertEqual(res["target"], "midjourney")


def chat_payload_reply(rewritten):
    import json

    data = json.loads(CHECK_REPLY)
    data["rewritten_prompt"] = rewritten
    return json.dumps(data)


class WarmGlow(unittest.TestCase):
    def test_warm_glow_wording_is_flagged_for_every_non_midjourney_target(self):
        for name in EXPECTED:
            if name == "midjourney":
                continue
            with self.subTest(name=name):
                res = lint_prompt("A bowl on a table in warm tungsten light.", target=targets.load_target(name))
                self.assertIn("warm-cast", kinds(res))

    def test_warm_glow_wording_is_allowed_for_midjourney(self):
        res = lint_prompt("A bowl on a table, warm glow, golden hour glow", target=targets.load_target("midjourney"))
        self.assertNotIn("warm-cast", kinds(res))

    def test_visible_effect_wording_is_not_flagged(self):
        res = lint_prompt(
            "A bowl on a table. Long soft shadows fall to the left and a pale amber edge runs along the rim.",
            target=targets.load_target("generic"),
        )
        self.assertNotIn("warm-cast", kinds(res))

    def test_no_target_means_no_target_rules(self):
        self.assertNotIn("warm-cast", kinds(lint_prompt("A bowl in warm glow.")))


class PromptsAndCli(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.taste = Path(self.dir) / "taste.md"
        shutil.copyfile(EXAMPLE, self.taste)
        self.addCleanup(shutil.rmtree, self.dir, True)
        patcher = mock.patch("requests.Session.request", side_effect=AssertionError("network call attempted"))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_check_system_adds_target_profile_and_length(self):
        t = targets.load_target("firefly")
        s = prompts.check_system(t)
        self.assertTrue(s.startswith(prompts.CHECK_SYSTEM))
        self.assertIn("TARGET MODEL: Adobe Firefly", s)
        self.assertIn("30-80 words", s)
        self.assertIn("No command words", s)
        self.assertEqual(prompts.check_system(None), prompts.CHECK_SYSTEM)

    def test_midjourney_system_text_requires_trailing_parameters(self):
        s = prompts.check_system(targets.load_target("midjourney"))
        self.assertIn("at the very end of the prompt", s)

    def test_cli_targets_command_lists_all(self):
        code, out, _ = run(["targets"])
        self.assertEqual(code, 0)
        for name in EXPECTED:
            self.assertIn(name, out)

    def test_cli_unknown_target_exits_2(self):
        code, _, err = run(["lint", "A bowl.", "--target", "dalle-9"])
        self.assertEqual(code, 2)
        self.assertIn("Unknown target", err)

    def test_cli_check_dry_run_uses_flag_then_taste_file_then_generic(self):
        code, out, _ = run(["check", "A bowl.", "--taste", str(self.taste), "--target", "flux", "--dry-run"])
        self.assertIn("Target: FLUX", out)
        self.assertIn("TARGET MODEL: FLUX", out)
        self.taste.write_text(self.taste.read_text() + "\n- Target: ideogram\n")
        code, out, _ = run(["check", "A bowl.", "--taste", str(self.taste), "--dry-run"])
        self.assertIn("Target: Ideogram", out)
        code, out, _ = run(["check", "A bowl.", "--taste", str(self.taste), "--target", "gpt-image", "--dry-run"])
        self.assertIn("Target: GPT Image", out)
        shutil.copyfile(EXAMPLE, self.taste)
        code, out, _ = run(["check", "A bowl.", "--taste", str(self.taste), "--dry-run"])
        self.assertIn("Target: Generic", out)

    def test_cli_lint_with_target_reports_warm_cast(self):
        code, out, _ = run(["lint", "A bowl in warm glow.", "--target", "gpt-image"])
        self.assertEqual(code, 1)
        self.assertIn("warm-cast", out)

    def test_cli_check_prints_target_and_json_includes_it(self):
        with mock.patch.object(GrokClient, "chat", return_value=CHECK_REPLY):
            code, out, _ = run(["check", "A table.", "--taste", str(self.taste), "--target", "seedream"], env={"XAI_API_KEY": "k"})
            self.assertIn("TARGET  Seedream", out)
            code, out, _ = run(["check", "A table.", "--taste", str(self.taste), "--target", "seedream", "--json"], env={"XAI_API_KEY": "k"})
            self.assertIn('"target": "seedream"', out)

    def test_cli_learn_dry_run_names_target(self):
        code, out, _ = run(["learn", "--taste", str(self.taste), "--note", "too harsh", "--target", "midjourney", "--dry-run"])
        self.assertEqual(code, 0)
        self.assertIn("TARGET MODEL: Midjourney", out)

    def test_imagine_defaults_to_grok_imagine_profile_not_the_taste_file_target(self):
        self.taste.write_text(self.taste.read_text() + "\n- Target: midjourney\n")
        code, out, _ = run(["imagine", "A table.", "--taste", str(self.taste), "--dry-run"])
        self.assertEqual(code, 0)
        self.assertIn("TARGET MODEL: Grok Imagine", out)


if __name__ == "__main__":
    unittest.main()


class PhraseStyle(unittest.TestCase):
    long_phrases = (
        "Quiet beach table, linen cloth in pale oatmeal, one terracotta ceramic bowl, sea-glass green water behind, "
        "low sun from the right, long soft shadows, fine film grain, empty sky above, soft focus on the horizon"
    )

    def test_comma_phrase_prompts_are_not_long_sentences_for_midjourney_and_firefly(self):
        for name in ("midjourney", "firefly"):
            res = lint_prompt(self.long_phrases, target=targets.load_target(name))
            self.assertNotIn("multi-fact-sentence", kinds(res), name)

    def test_long_sentences_still_flagged_for_generic(self):
        res = lint_prompt(self.long_phrases, target=targets.load_target("generic"))
        self.assertIn("multi-fact-sentence", kinds(res))

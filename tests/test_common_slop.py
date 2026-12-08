import re
import subprocess
import sys
import unittest

from tests.helpers import ROOT

SKILL = ROOT / "skill" / "unslop-my-image-prompt"
DOC = ROOT / "docs" / "COMMON-SLOP.md"
COPY = SKILL / "references" / "COMMON-SLOP.md"
README = ROOT / "README.md"
HOW = ROOT / "docs" / "HOW-IT-WORKS.md"
BANNED = ["elevate", "game-changer", "gatekeep", "quietly"]
MAX_LINES = 60
MAX_WORDS = 900


class CommonSlopFile(unittest.TestCase):
    def test_file_exists_and_is_synced_byte_for_byte(self):
        self.assertTrue(DOC.is_file())
        self.assertTrue(COPY.is_file())
        self.assertEqual(DOC.read_bytes(), COPY.read_bytes())
        proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "sync_skill.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_file_stays_small(self):
        text = DOC.read_text()
        self.assertLessEqual(len(text.splitlines()), MAX_LINES)
        self.assertLessEqual(len(text.split()), MAX_WORDS)

    def test_lists_the_usual_quality_boosters_in_a_table(self):
        low = DOC.read_text().lower()
        for phrase in ("8k", "masterpiece", "best quality", "ultra detailed", "trending on artstation", "cinematic lighting", "octane render", "stunning"):
            self.assertIn(phrase, low, phrase)
        self.assertIn("| Phrase | What to do instead |", DOC.read_text())

    def test_no_banned_words_or_email_addresses(self):
        low = DOC.read_text().lower()
        for word in BANNED:
            self.assertNotIn(word, low, word)
        self.assertEqual(re.findall(r"[\w.]+@[\w.]+", low), [])


class NoTasteFilePath(unittest.TestCase):
    def test_skill_scans_common_slop_every_time(self):
        text = (SKILL / "SKILL.md").read_text()
        self.assertIn("`references/COMMON-SLOP.md`", text)
        self.assertIn("`references/SLOP-DEFAULTS.md`", text)

    def test_skill_describes_scoring_without_a_taste_file(self):
        text = (SKILL / "SKILL.md").read_text()
        self.assertIn("**No taste file:**", text)
        self.assertIn("`taste_fit` n/a", text)
        self.assertIn("/50", text)
        self.assertIn("35 or more of 50", text)
        self.assertIn("offer `references/TASTE-TEMPLATE.md`", text)

    def test_readme_opens_with_one_plain_promise(self):
        readme = README.read_text()
        self.assertIn("Paste an image prompt. Get back a better one, without the generic AI clichés.", readme)
        self.assertIn("](docs/HOW-IT-WORKS.md)", readme)

    def test_readme_is_short_and_plain(self):
        readme = README.read_text()
        self.assertLessEqual(len(readme.splitlines()), 60)
        low = readme.lower()
        for term in ("taste_fit", "target profile", "/50", "/60", "no_defaults", "scan", "references/"):
            self.assertNotIn(term, low, term)

    def test_readme_top_shows_one_before_after_prompt_pair(self):
        readme = README.read_text()
        top = readme[: readme.index("## Install")]
        self.assertIn("## Before and after", top)
        self.assertEqual(top.count("**Before**"), 1)
        self.assertEqual(top.count("**After**"), 1)
        self.assertIn("**Before** (fails)", top)
        self.assertIn("**After** (passes)", top)

    def test_how_it_works_keeps_all_three_scored_before_after_pairs(self):
        how = HOW.read_text()
        self.assertGreaterEqual(how.count("Before:"), 3)
        self.assertGreaterEqual(how.count("After:"), 3)
        self.assertGreaterEqual(len(re.findall(r"FAIL \d+/50 → PASS \d+/50", how)), 3)
        self.assertIn("Paste a prompt, get a fix.", how)


if __name__ == "__main__":
    unittest.main()

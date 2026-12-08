import re
import subprocess
import sys
import unittest

from tests.helpers import ROOT

SKILL = ROOT / "skill" / "unslop-my-image-prompt"
DOC = ROOT / "docs" / "SLOP-DEFAULTS.md"
COPY = SKILL / "references" / "SLOP-DEFAULTS.md"
HOW = ROOT / "docs" / "HOW-IT-WORKS.md"
README = ROOT / "README.md"
PATTERNS = [
    "Default people",
    "Default settings",
    "Default props",
    "Default styling",
    "Default finish",
    "Fake realism and filler detail",
]
BANNED = ["elevate", "game-changer", "gatekeep", "quietly"]


def sections(text):
    parts = re.split(r"(?m)^## ", text)
    return {p.split("\n", 1)[0].strip(): p for p in parts[1:]}


class SlopReference(unittest.TestCase):
    def test_reference_exists_and_is_synced(self):
        self.assertTrue(DOC.is_file())
        self.assertEqual(DOC.read_bytes(), COPY.read_bytes())
        proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "sync_skill.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_each_pattern_has_hits_test_why_and_fix(self):
        secs = sections(DOC.read_text())
        for i, name in enumerate(PATTERNS, 1):
            with self.subTest(pattern=name):
                key = f"{i}. {name}"
                self.assertIn(key, secs)
                for label in ("**Hits:**", "**Test:**", "**Why:**", "**Fix with:**"):
                    self.assertIn(label, secs[key])

    def test_three_questions_and_counting_rules_are_stated(self):
        text = DOC.read_text()
        for word in ("**Drop-in.**", "**Job.**", "**Swap.**"):
            self.assertIn(word, text)
        self.assertIn("3 or more hits cap it at 4", text)
        self.assertIn("loses 2 per hit", text)
        self.assertIn("asks for by name is not a hit", text)

    def test_credit_is_in_the_reference_and_readme(self):
        for text in (DOC.read_text(), HOW.read_text(), README.read_text()):
            self.assertIn("https://github.com/heydamir/unslop", text)
            self.assertIn("Damir Sokolovsky", text)
            self.assertIn("CC BY 4.0", text)

    def test_no_banned_words_in_new_text(self):
        for path in (DOC, COPY, SKILL / "SKILL.md"):
            low = path.read_text().lower()
            for word in BANNED:
                self.assertNotIn(word, low, f"{word} in {path.name}")

    def test_no_email_addresses_or_color_preferences_in_the_reference(self):
        low = DOC.read_text().lower()
        self.assertEqual(re.findall(r"[\w.]+@[\w.]+", low), [])
        self.assertNotIn("pink", low)


class SkillWiring(unittest.TestCase):
    def test_skill_points_to_the_reference_in_scan_and_score(self):
        text = (SKILL / "SKILL.md").read_text()
        self.assertIn("`references/SLOP-DEFAULTS.md`", text)
        self.assertIn("six patterns", text)
        self.assertIn("six dimensions", text)
        self.assertIn("`no_defaults`", text)
        self.assertIn("3 or more hits cap it at 4", text)
        self.assertIn("never another stock item", text)

    def test_readme_example_shows_slop_hits_and_labels_itself(self):
        text = HOW.read_text()
        self.assertIn("example output, not a recorded run", text)
        self.assertIn("SLOP HITS", text)
        self.assertIn("elevated", text)
        m = re.search(r"SLOP HITS\n(.*?)\n\nRULES BROKEN", text, re.S)
        self.assertIsNotNone(m)
        hits = [l for l in m.group(1).splitlines() if l.strip()]
        self.assertGreaterEqual(len(hits), 3)

    def test_readme_scores_add_up(self):
        text = HOW.read_text()
        scores = [int(n) for n in re.findall(r"(?m)^  (?:camera_only|one_fact|no_negatives|light_effect|no_defaults|taste_fit)\s+(\d+)/10", text)]
        self.assertEqual(len(scores), 6)
        total = re.search(r"total (\d+)/60, pass line 42", text)
        self.assertIsNotNone(total)
        self.assertEqual(sum(scores), int(total.group(1)))
        self.assertLess(sum(scores), 42)


if __name__ == "__main__":
    unittest.main()

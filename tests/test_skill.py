import re
import subprocess
import sys
import unittest

from tests.helpers import ROOT

SKILL = ROOT / "skill" / "unslop-my-image-prompt"


class SkillTests(unittest.TestCase):
    def test_frontmatter_has_name_and_description(self):
        text = (SKILL / "SKILL.md").read_text()
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        fm = m.group(1)
        self.assertRegex(fm, r"(?m)^name: unslop-my-image-prompt$")
        self.assertRegex(fm, r"(?m)^description: .{80,}")

    def test_skill_is_thin(self):
        words = len((SKILL / "SKILL.md").read_text().split())
        self.assertLess(words, 900)

    def test_every_referenced_file_exists(self):
        text = (SKILL / "SKILL.md").read_text()
        for ref in set(re.findall(r"`(references/[^`<>]+?\.md)`", text)):
            self.assertTrue((SKILL / ref).is_file(), ref)
        self.assertTrue((SKILL / "references" / "targets").is_dir())

    def test_references_match_the_shared_files(self):
        proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "sync_skill.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_skill_states_the_scoring_rules(self):
        text = (SKILL / "SKILL.md").read_text()
        self.assertIn("42 or more out of 60", text)
        self.assertIn("no dimension below 5", text)
        self.assertIn("Never write to the taste file without the user's explicit approval", text)
        self.assertIn("seen 2x", text)
        self.assertIn("*inferred*", text)


if __name__ == "__main__":
    unittest.main()

import re
import unittest

from tests.helpers import ROOT

SKILL = ROOT / "skill" / "unslop-my-image-prompt" / "SKILL.md"
METHOD = ROOT / "docs" / "METHOD.md"
LOG = ROOT / "templates" / "PICK-LOG-TEMPLATE.md"
HOW = ROOT / "docs" / "HOW-IT-WORKS.md"


def section(text, title):
    m = re.search(r"(?ms)^## " + re.escape(title) + r"\n(.*?)(?=^## |\Z)", text)
    return m.group(1) if m else ""


class FixTests(unittest.TestCase):
    def test_write_step_guards_inferred_scope_and_deleted_lines(self):
        loop = section(SKILL.read_text(), "The correction loop")
        self.assertIn("If its scope is *inferred*, or it would delete or replace an existing line, show that part and get an explicit yes for it too.", loop)
        self.assertIn("Otherwise keep the old line.", loop)
        self.assertNotIn("Delete an old line", SKILL.read_text())

    def test_score_scale_in_skill_and_method(self):
        for path in (SKILL, METHOD):
            text = path.read_text()
            for band in ("9–10", "7–8", "5–6", "3–4", "1–2"):
                self.assertIn(band, text, f"{band} in {path.name}")
        self.assertIn("Midjourney parameters placed mid-prompt lower `taste_fit` by 2", SKILL.read_text())
        self.assertIn("42 or more out of 60", SKILL.read_text())
        self.assertIn("no dimension below 5", SKILL.read_text())

    def test_subject_is_not_swapped_silently(self):
        text = SKILL.read_text()
        self.assertIn("keep the closest version of it. Say what changed and why; never swap it out silently.", text)

    def test_no_file_access_is_in_the_correction_loop(self):
        loop = section(SKILL.read_text(), "The correction loop")
        self.assertIn("No file access", loop)
        self.assertIn("Print each new log row for the user to paste", loop)

    def test_promoted_and_dropped_rows_fit_the_columns(self):
        for path in (SKILL, LOG):
            self.assertIn("Before and After are `-`", path.read_text(), path.name)

    def test_readme_repeat_wording_matches_skill(self):
        readme = HOW.read_text()
        self.assertNotIn("may not match", readme)
        self.assertIn("The same correction counts as a repeat on a different image or in different words.", readme)


if __name__ == "__main__":
    unittest.main()

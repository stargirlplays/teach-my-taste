import unittest

from tastekit.lint import lint_prompt
from tests.helpers import EXAMPLE


def kinds(res):
    return [f["kind"] for f in res["findings"]]


class LintTests(unittest.TestCase):
    taste = EXAMPLE.read_text()

    def test_negative_flagged(self):
        self.assertIn("negative", kinds(lint_prompt("A beach table without any people.")))

    def test_leave_out_with_plural_and_case(self):
        res = lint_prompt("A SEAGULL stands on a table.", self.taste)
        self.assertIn("leave-out-item", kinds(res))

    def test_leave_out_multiword(self):
        res = lint_prompt("A bottle sits near a lighthouse.", self.taste)
        self.assertEqual(kinds(res).count("leave-out-item"), 1)

    def test_either_or_and_story(self):
        res = lint_prompt("A bowl or a cup sits there because it feels calm.")
        self.assertIn("either-or", kinds(res))
        self.assertIn("story-or-reason", kinds(res))

    def test_unnamed_shade(self):
        self.assertIn("unnamed-shade", kinds(lint_prompt("A pink wall.")))
        self.assertNotIn("unnamed-shade", kinds(lint_prompt("A bubblegum pink wall.")))

    def test_clean_prompt_has_no_findings(self):
        clean = (
            "A cream linen cloth covers a round wooden table. A terracotta bowl sits at the center. "
            "Soft overcast light gives even color. Plain sky fills the top third."
        )
        self.assertEqual(lint_prompt(clean, self.taste)["findings"], [])

    def test_long_sentence(self):
        long_s = " ".join(["word"] * 40) + "."
        self.assertIn("multi-fact-sentence", kinds(lint_prompt(long_s)))


if __name__ == "__main__":
    unittest.main()

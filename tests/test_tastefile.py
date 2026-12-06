import unittest

from tastekit import tastefile as tf
from tests.helpers import EXAMPLE, TEMPLATE


class TasteFileTests(unittest.TestCase):
    text = EXAMPLE.read_text()

    def test_sections_found(self):
        titles = [s[0] for s in tf.sections(self.text)]
        self.assertEqual(len(titles), 9)
        self.assertIn("7. Leave out", titles)

    def test_find_section_loose(self):
        self.assertEqual(tf.find_section(self.text, "Palette rules")[0], "2. Palette rules")
        self.assertEqual(tf.find_section(self.text, "styling")[0], "5. Styling and props")
        self.assertIsNone(tf.find_section(self.text, "Nonexistent"))

    def test_clean_for_model_drops_comments_and_placeholders(self):
        cleaned = tf.clean_for_model(TEMPLATE.read_text())
        self.assertNotIn("<!--", cleaned)
        self.assertNotIn("<fill in", cleaned)
        self.assertIn("The brief for this image wins", cleaned)

    def test_template_leave_out_is_empty_until_filled(self):
        self.assertEqual(tf.leave_out_items(TEMPLATE.read_text()), [])

    def test_add_change_remove(self):
        props = [
            {"action": "add", "section": "Palette rules", "new": "Warm cream leads on paper goods.", "why": "w", "user_words": "u"},
            {"action": "change", "old": "Hands appear only holding one object.", "new": "Hands appear only holding one small object.", "why": "w"},
            {"action": "remove", "old": "Seagulls"},
        ]
        new, applied, skipped = tf.apply_proposals(self.text, props, today="2026-12-05")
        self.assertEqual(len(applied), 3)
        self.assertEqual(skipped, [])
        self.assertIn("- Warm cream leads on paper goods.", new)
        self.assertIn("one small object", new)
        self.assertNotIn("- Seagulls", new)
        self.assertIn("2026-12-05", new)

    def test_add_lands_in_the_right_section(self):
        new, _, _ = tf.apply_proposals(self.text, [{"action": "add", "section": "Light", "new": "Rule X."}])
        lines = new.splitlines()
        i = lines.index("- Rule X.")
        heads = [l for l in lines[:i] if l.startswith("## ")]
        self.assertTrue(heads[-1].startswith("## 3."))

    def test_unknown_section_goes_to_unsorted(self):
        new, applied, _ = tf.apply_proposals(self.text, [{"action": "add", "section": "Zzz", "new": "Rule Y."}])
        self.assertEqual(len(applied), 1)
        self.assertIn("## " + tf.UNSORTED, new)

    def test_change_with_missing_old_is_skipped(self):
        _, applied, skipped = tf.apply_proposals(self.text, [{"action": "change", "old": "not in file", "new": "x"}])
        self.assertEqual(applied, [])
        self.assertEqual(len(skipped), 1)

    def test_diff(self):
        new, _, _ = tf.apply_proposals(self.text, [{"action": "add", "section": "Light", "new": "Rule Z."}])
        d = tf.unified_diff(self.text, new, "t.md")
        self.assertIn("+- Rule Z.", d)
        self.assertEqual(tf.unified_diff(self.text, self.text), "")


if __name__ == "__main__":
    unittest.main()

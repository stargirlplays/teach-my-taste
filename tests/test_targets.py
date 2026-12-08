import re
import unittest

from tests.helpers import ROOT, TEMPLATE

TARGETS = ROOT / "targets"
HOW = ROOT / "docs" / "HOW-IT-WORKS.md"
EXPECTED = ["generic", "gpt-image", "nano-banana", "firefly", "seedream", "midjourney", "flux", "ideogram", "grok-imagine"]


def profile(name):
    return (TARGETS / f"{name}.md").read_text(encoding="utf-8")


def settings(text):
    m = re.search(r"^## Settings\s*$(.*?)(?=^##\s|\Z)", text, re.S | re.M)
    out = {}
    if m:
        for line in m.group(1).splitlines():
            s = re.match(r"^\s*-\s*([a-z-]+)\s*:\s*(.+?)\s*$", line)
            if s:
                out[s.group(1)] = s.group(2).lower()
    return out


class ProfileFiles(unittest.TestCase):
    def test_targets_folder_has_exactly_the_expected_profiles(self):
        self.assertEqual(sorted(p.stem for p in TARGETS.glob("*.md")), sorted(EXPECTED))

    def test_readme_targets_table_lists_every_profile_in_display_order(self):
        text = HOW.read_text(encoding="utf-8")
        section = re.search(r"^## Targets\s*$(.*?)(?=^##\s|\Z)", text, re.S | re.M).group(1)
        rows = re.findall(r"^\|\s*(?:\[)?`([a-z0-9-]+)`", section, re.M)
        self.assertEqual(rows, EXPECTED)
        self.assertIn("`generic` (default)", section)

    def test_every_profile_has_settings_and_sections(self):
        for name in EXPECTED:
            with self.subTest(name=name):
                raw = profile(name)
                self.assertTrue(raw.startswith(f"# Target: {name}\n"), name)
                s = settings(raw)
                self.assertIn("label", s)
                self.assertIn(s.get("params"), ("none", "suffix"))
                self.assertIn(s.get("warm-words"), ("flag", "ok"))
                self.assertRegex(s.get("length", ""), r"^\d+-\d+ words$")
                for heading in ("## Settings", "## How this target reads prompts", "## Wording rules", "## Sources"):
                    self.assertIn(heading, raw)

    def test_profiles_with_vendor_sources_cite_urls(self):
        for name in EXPECTED:
            if name == "generic":
                continue
            self.assertRegex(profile(name), r"https://", name)

    def test_only_midjourney_uses_parameter_suffix(self):
        suffix = [n for n in EXPECTED if settings(profile(n)).get("params") == "suffix"]
        self.assertEqual(suffix, ["midjourney"])
        self.assertEqual(settings(profile("midjourney")).get("warm-words"), "ok")

    def test_nano_banana_profile_favors_short_edits(self):
        text = profile("nano-banana")
        self.assertIn("change only", text)
        self.assertIn("Keep everything else exactly the same", text)

    def test_template_lists_every_target(self):
        text = TEMPLATE.read_text(encoding="utf-8")
        for name in EXPECTED:
            self.assertIn(name, text)


if __name__ == "__main__":
    unittest.main()

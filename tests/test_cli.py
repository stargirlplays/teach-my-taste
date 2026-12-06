import contextlib
import io
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tastekit import cli
from tastekit.client import GrokClient
from tests.helpers import CHECK_REPLY, EXAMPLE, LEARN_REPLY, FakeResponse


def run(argv, env=None):
    out, err = io.StringIO(), io.StringIO()
    with mock.patch.dict("os.environ", env or {}, clear=False), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(argv)
    return code, out.getvalue(), err.getvalue()


class NoNetwork(unittest.TestCase):
    """Every test here must work with no key and no network."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.taste = Path(self.dir) / "taste.md"
        shutil.copyfile(EXAMPLE, self.taste)
        patcher = mock.patch("requests.Session.request", side_effect=AssertionError("network call attempted"))
        patcher.start()
        self.addCleanup(patcher.stop)
        env = mock.patch.dict("os.environ", {}, clear=False)
        env.start()
        self.addCleanup(env.stop)
        import os

        os.environ.pop("XAI_API_KEY", None)
        self.addCleanup(shutil.rmtree, self.dir, True)

    def test_check_dry_run_needs_no_key(self):
        code, out, _ = run(["check", "A seagull without people.", "--taste", str(self.taste), "--dry-run"])
        self.assertEqual(code, 0)
        self.assertIn("DRY RUN", out)
        self.assertIn("https://api.x.ai/v1/chat/completions", out)
        self.assertIn("Bearer ***", out)
        self.assertIn("leave-out-item", out)
        self.assertIn("grok-4.7", out)

    def test_check_without_key_fails_cleanly(self):
        code, _, err = run(["check", "A table.", "--taste", str(self.taste)])
        self.assertEqual(code, 2)
        self.assertIn("XAI_API_KEY", err)

    def test_dry_run_never_prints_the_key(self):
        code, out, _ = run(["check", "A table.", "--taste", str(self.taste), "--dry-run"], env={"XAI_API_KEY": "sekret-123"})
        self.assertNotIn("sekret-123", out)

    def test_learn_dry_run_writes_nothing(self):
        before = self.taste.read_text()
        code, out, _ = run(["learn", "--taste", str(self.taste), "--note", "too harsh", "--dry-run"])
        self.assertEqual(code, 0)
        self.assertEqual(self.taste.read_text(), before)
        self.assertFalse((Path(self.dir) / "PICK-LOG.md").exists())
        self.assertIn("no (no --apply)", out)

    def test_lint_command_offline(self):
        code, out, _ = run(["lint", "A seagull on a table.", "--taste", str(self.taste)])
        self.assertEqual(code, 1)
        self.assertIn("leave-out-item", out)

    def test_init_writes_template_and_refuses_overwrite(self):
        dest = Path(self.dir) / "mine.md"
        self.assertEqual(run(["init", "--out", str(dest)])[0], 0)
        self.assertTrue(dest.exists())
        self.assertEqual(run(["init", "--out", str(dest)])[0], 2)

    def test_check_with_mocked_api_prints_report(self):
        with mock.patch.object(GrokClient, "chat", return_value=CHECK_REPLY):
            code, out, _ = run(["check", "A seagull, no people.", "--taste", str(self.taste)], env={"XAI_API_KEY": "k"})
        self.assertEqual(code, 1)  # score 22 < 35
        self.assertIn("total 22/50", out)
        self.assertIn("FAIL", out)
        self.assertIn("REWRITTEN PROMPT", out)

    def test_learn_without_apply_leaves_taste_file_alone_but_logs(self):
        before = self.taste.read_text()
        with mock.patch.object(GrokClient, "chat", return_value=LEARN_REPLY):
            code, out, _ = run(["learn", "--taste", str(self.taste), "--note", "starfish again"], env={"XAI_API_KEY": "k"})
        self.assertEqual(code, 0)
        self.assertEqual(self.taste.read_text(), before)
        self.assertIn("NOT changed", out)
        self.assertIn("+- Props are handmade ceramic", out)
        log = (Path(self.dir) / "PICK-LOG.md").read_text()
        self.assertIn("| Open |", log)

    def test_learn_apply_writes_and_marks_promoted(self):
        with mock.patch.object(GrokClient, "chat", return_value=LEARN_REPLY):
            code, out, _ = run(["learn", "--taste", str(self.taste), "--note", "starfish again", "--apply"], env={"XAI_API_KEY": "k"})
        text = self.taste.read_text()
        self.assertIn("- Props are handmade ceramic or wood", text)
        self.assertIn("- Souvenir shells", text)
        self.assertIn("Taste file updated", out)
        self.assertEqual((Path(self.dir) / "PICK-LOG.md").read_text().count("| Promoted |"), 2)

    def test_repeated_correction_is_flagged_as_candidate(self):
        env = {"XAI_API_KEY": "k"}
        with mock.patch.object(GrokClient, "chat", return_value=LEARN_REPLY):
            _, first, _ = run(["learn", "--taste", str(self.taste), "--note", "starfish again"], env=env)
            _, second, _ = run(["learn", "--taste", str(self.taste), "--note", "starfish again"], env=env)
        self.assertNotIn("CANDIDATE RULE", first)
        self.assertIn("CANDIDATE RULE: seen 2x", second)
        self.assertIn("| Candidate |", (Path(self.dir) / "PICK-LOG.md").read_text())

    def test_learn_needs_some_input(self):
        self.assertEqual(run(["learn", "--taste", str(self.taste)])[0], 2)

    def test_imagine_saves_image_with_mocked_api(self):
        out_dir = Path(self.dir) / "img"
        with mock.patch.object(GrokClient, "chat", return_value=CHECK_REPLY), mock.patch.object(
            GrokClient, "image", return_value={"url": "https://example.test/a.jpg"}
        ), mock.patch.object(GrokClient, "download", return_value=b"IMG"):
            code, out, _ = run(["imagine", "A beach table.", "--taste", str(self.taste), "--out", str(out_dir)], env={"XAI_API_KEY": "k"})
        self.assertEqual(code, 0)
        files = sorted(p.suffix for p in out_dir.iterdir())
        self.assertEqual(files, [".jpg", ".txt"])
        self.assertIn("Saved", out)

    def test_imagine_dry_run_shows_both_requests(self):
        code, out, _ = run(["imagine", "A table.", "--taste", str(self.taste), "--dry-run"])
        self.assertEqual(code, 0)
        self.assertIn("images/generations", out)
        self.assertIn("chat/completions", out)


if __name__ == "__main__":
    unittest.main()

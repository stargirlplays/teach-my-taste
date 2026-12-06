import unittest
from unittest import mock

from tastekit import core
from tastekit.client import ApiError, GrokClient, MissingKey
from tests.helpers import CHECK_REPLY, EXAMPLE, FakeResponse, chat_payload


class ParseTests(unittest.TestCase):
    def test_fenced_json(self):
        self.assertEqual(core.parse_json('```json\n{"a": 1}\n```'), {"a": 1})

    def test_prose_around_json(self):
        self.assertEqual(core.parse_json('Sure! {"a": 2} Hope that helps'), {"a": 2})

    def test_garbage_raises(self):
        with self.assertRaises(core.ModelOutputError):
            core.parse_json("no json here")


class ScoreTests(unittest.TestCase):
    def test_total_is_computed_locally(self):
        scores = {d: {"score": 8} for d in core.prompts.DIMENSIONS}
        rep = core.score_report(scores)
        self.assertEqual(rep["total"], 40)
        self.assertTrue(rep["passed"])

    def test_low_dimension_fails_even_with_high_total(self):
        scores = {d: {"score": 10} for d in core.prompts.DIMENSIONS}
        scores["no_negatives"] = {"score": 2}
        rep = core.score_report(scores)
        self.assertEqual(rep["total"], 42)
        self.assertFalse(rep["passed"])
        self.assertEqual(rep["low_dimensions"], ["no_negatives"])

    def test_bad_values_clamped(self):
        rep = core.score_report({"camera_only": {"score": 99}, "one_fact": {"score": "x"}})
        self.assertEqual(rep["rows"][0]["score"], 10)
        self.assertEqual(rep["rows"][1]["score"], 1)
        self.assertEqual(rep["rows"][2]["score"], 1)  # missing


class ClientTests(unittest.TestCase):
    def test_request_shape_without_key(self):
        c = GrokClient(api_key="", model="m1")
        req = c.chat_request("sys", "usr")
        self.assertEqual(req["url"], "https://api.x.ai/v1/chat/completions")
        self.assertEqual(req["json"]["model"], "m1")
        self.assertEqual([m["role"] for m in req["json"]["messages"]], ["system", "user"])
        img = c.image_request("p", "3:4")
        self.assertEqual(img["url"], "https://api.x.ai/v1/images/generations")
        self.assertEqual(img["json"]["aspect_ratio"], "3:4")

    def test_defaults(self):
        with mock.patch.dict("os.environ", {}, clear=True):
            c = GrokClient()
        self.assertEqual(c.model, "grok-4.7")
        self.assertEqual(c.image_model, "grok-imagine-image-2.0")

    def test_env_model_override(self):
        with mock.patch.dict("os.environ", {"TASTEKIT_MODEL": "grok-x"}, clear=True):
            self.assertEqual(GrokClient().model, "grok-x")

    def test_missing_key_raises_before_network(self):
        session = mock.Mock()
        c = GrokClient(api_key="", session=session)
        with self.assertRaises(MissingKey):
            c.chat("s", "u")
        session.request.assert_not_called()

    def test_chat_sends_bearer_and_returns_content(self):
        session = mock.Mock()
        session.request.return_value = FakeResponse(200, chat_payload("hi"))
        c = GrokClient(api_key="k123", session=session)
        self.assertEqual(c.chat("s", "u"), "hi")
        self.assertEqual(session.request.call_args.kwargs["headers"]["Authorization"], "Bearer k123")

    def test_retry_on_429_then_ok(self):
        session = mock.Mock()
        session.request.side_effect = [FakeResponse(429, {}, text="slow"), FakeResponse(200, chat_payload("ok"))]
        c = GrokClient(api_key="k", session=session)
        with mock.patch("tastekit.client.time.sleep"):
            self.assertEqual(c.chat("s", "u"), "ok")
        self.assertEqual(session.request.call_count, 2)

    def test_error_raises(self):
        session = mock.Mock()
        session.request.return_value = FakeResponse(401, {}, text="bad key")
        with self.assertRaises(ApiError):
            GrokClient(api_key="k", session=session).chat("s", "u")


class RunCheckTests(unittest.TestCase):
    def test_run_check_with_mocked_api(self):
        c = GrokClient(api_key="k")
        with mock.patch.object(GrokClient, "chat", return_value=CHECK_REPLY) as chat:
            res = core.run_check(c, "A seagull on a beach, no people.", EXAMPLE.read_text())
        self.assertEqual(res["report"]["total"], 22)
        self.assertFalse(res["report"]["passed"])
        self.assertIn("negative", [f["kind"] for f in res["local_findings"]])
        self.assertEqual(res["rewrite_findings"], [])
        user_msg = chat.call_args.args[1]
        self.assertIn("LOCAL CHECK FINDINGS", user_msg)
        self.assertNotIn("<!--", user_msg)

    def test_rewrite_that_still_breaks_rules_is_flagged(self):
        bad = '{"scores": {}, "broken_rules": [], "rewritten_prompt": "A seagull on a table without people."}'
        with mock.patch.object(GrokClient, "chat", return_value=bad):
            res = core.run_check(GrokClient(api_key="k"), "x", EXAMPLE.read_text())
        kinds = [f["kind"] for f in res["rewrite_findings"]]
        self.assertIn("negative", kinds)
        self.assertIn("leave-out-item", kinds)


if __name__ == "__main__":
    unittest.main()

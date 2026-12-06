import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "saltmarsh-taste.md"
TEMPLATE = ROOT / "templates" / "TASTE-TEMPLATE.md"

CHECK_REPLY = json.dumps(
    {
        "scores": {
            "camera_only": {"score": 4, "note": "mood words"},
            "one_fact": {"score": 6, "note": "either-or"},
            "no_negatives": {"score": 3, "note": "'no people'"},
            "light_effect": {"score": 7, "note": "ok"},
            "taste_fit": {"score": 2, "note": "seagull, anchor"},
        },
        "broken_rules": [{"rule": "Seagulls", "why": "on the leave-out list"}],
        "rewritten_prompt": "A cream tablecloth covers a round wooden table. Sea-glass green water fills the lower third. Soft overcast light gives even color and a faint shadow.",
    }
)

LEARN_REPLY = json.dumps(
    {
        "proposals": [
            {
                "action": "add",
                "section": "Styling and props",
                "old": None,
                "new": "Props are handmade ceramic or wood, never souvenir-shop objects.",
                "why": "souvenir objects read as stock",
                "inferred_why": False,
                "user_words": "starfish again, reads as a souvenir shop",
            },
            {
                "action": "add",
                "section": "Leave out",
                "old": None,
                "new": "Souvenir shells",
                "why": "same correction",
                "inferred_why": True,
                "user_words": "starfish again, reads as a souvenir shop",
            },
        ],
        "skipped": [{"what": "terracotta bowl", "why": "one-off subject"}],
    }
)


class FakeResponse:
    def __init__(self, status=200, payload=None, content=b"", text=""):
        self.status_code = status
        self._payload = payload
        self.content = content
        self.text = text or json.dumps(payload or {})

    def json(self):
        return self._payload


def chat_payload(content):
    return {"choices": [{"message": {"content": content}}]}

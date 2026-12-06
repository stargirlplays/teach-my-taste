"""Thin xAI API client. OpenAI-compatible endpoints, plain `requests`.

Docs: https://docs.x.ai/docs
"""
from __future__ import annotations

import os
import time
from typing import Any, Dict, Optional

import requests

DEFAULT_BASE_URL = "https://api.x.ai/v1"
# Defaults checked against https://docs.x.ai/docs/models (December 2026).
# Both can be overridden with --model / --image-model or the env vars below.
DEFAULT_MODEL = "grok-4.7"
DEFAULT_IMAGE_MODEL = "grok-imagine-image-2.0"


class ApiError(RuntimeError):
    pass


class MissingKey(ApiError):
    pass


class GrokClient:
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        image_model: Optional[str] = None,
        timeout: float = 120.0,
        session: Optional[requests.Session] = None,
    ):
        self.api_key = api_key if api_key is not None else os.environ.get("XAI_API_KEY", "")
        self.base_url = (base_url or os.environ.get("XAI_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        self.model = model or os.environ.get("TASTEKIT_MODEL") or DEFAULT_MODEL
        self.image_model = (
            image_model or os.environ.get("TASTEKIT_IMAGE_MODEL") or DEFAULT_IMAGE_MODEL
        )
        self.timeout = timeout
        self.session = session or requests.Session()

    # ---- request builders (also used by --dry-run) ----
    def chat_request(self, system: str, user: str, json_mode: bool = True) -> Dict[str, Any]:
        body: Dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        return {"method": "POST", "url": f"{self.base_url}/chat/completions", "json": body}

    def image_request(self, prompt: str, aspect_ratio: Optional[str] = None) -> Dict[str, Any]:
        body: Dict[str, Any] = {"model": self.image_model, "prompt": prompt, "n": 1}
        if aspect_ratio:
            body["aspect_ratio"] = aspect_ratio
        return {"method": "POST", "url": f"{self.base_url}/images/generations", "json": body}

    # ---- transport ----
    def _headers(self) -> Dict[str, str]:
        if not self.api_key:
            raise MissingKey("XAI_API_KEY is not set. Get a key at https://console.x.ai, then: export XAI_API_KEY=...")
        return {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}

    def _send(self, req: Dict[str, Any], retries: int = 2) -> Dict[str, Any]:
        headers = self._headers()
        last = ""
        for attempt in range(retries + 1):
            resp = self.session.request(
                req["method"], req["url"], headers=headers, json=req["json"], timeout=self.timeout
            )
            if resp.status_code == 200:
                return resp.json()
            last = f"HTTP {resp.status_code}: {resp.text[:300]}"
            if resp.status_code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(2 ** attempt)
                continue
            break
        raise ApiError(last)

    def chat(self, system: str, user: str, json_mode: bool = True) -> str:
        data = self._send(self.chat_request(system, user, json_mode))
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ApiError(f"Unexpected chat response shape: {str(data)[:200]}") from exc

    def image(self, prompt: str, aspect_ratio: Optional[str] = None) -> Dict[str, Any]:
        """Returns {"url": ...} or {"b64_json": ...} for the first image."""
        data = self._send(self.image_request(prompt, aspect_ratio))
        try:
            return data["data"][0]
        except (KeyError, IndexError, TypeError) as exc:
            raise ApiError(f"Unexpected image response shape: {str(data)[:200]}") from exc

    def download(self, url: str) -> bytes:
        resp = self.session.get(url, timeout=self.timeout)
        if resp.status_code != 200:
            raise ApiError(f"Image download failed: HTTP {resp.status_code}")
        return resp.content

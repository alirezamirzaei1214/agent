"""Single LLM interface. Swap models via .env only:
OPENAI_API_KEY, OPENAI_BASE_URL, LLM_MODEL.
If no key is set, a deterministic RuleBasedLLM keeps the whole agent testable.
"""
import json
import os

import requests

from app.core.logging import setup_logging
setup_logging()
import logging
log = logging.getLogger("llm")


class LLMResponse:
    def __init__(self, text: str, tool_calls: list[dict] | None = None):
        self.text = text
        self.tool_calls = tool_calls or []


class BaseLLM:
    def chat(self, system: str, history: list[dict], tools_schema: list[dict] | None = None) -> LLMResponse:
        raise NotImplementedError


class OpenAICompatibleLLM(BaseLLM):
    """Works with OpenAI, Azure, Groq, Ollama, freemodel... any OpenAI-style API."""

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY", "")
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        self.model = os.getenv("LLM_MODEL", "gpt-4o-mini")
        self.timeout = int(os.getenv("LLM_TIMEOUT", "30"))

    def chat(self, system, history, tools_schema=None):
        body = {"model": self.model,
                "messages": [{"role": "system", "content": system}] + history,
                "temperature": 0.3}
        if tools_schema:
            body["tools"] = [{"type": "function", "function": t} for t in tools_schema]
        r = requests.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}",
                     "Content-Type": "application/json"},
            json=body, timeout=self.timeout)
        r.raise_for_status()
        data = r.json()
        msg = data["choices"][0]["message"]
        calls = [{"name": c["function"]["name"],
                  "arguments": json.loads(c["function"]["arguments"] or "{}")}
                 for c in msg.get("tool_calls", [])]
        return LLMResponse(msg.get("content") or "", calls)


class RuleBasedLLM(BaseLLM):
    """No-API fallback: orchestrator drives a deterministic flow.
    Used for tests, offline dev and as a safety net."""

    def chat(self, system, history, tools_schema=None):
        return LLMResponse("")


def get_llm() -> BaseLLM:
    if os.getenv("OPENAI_API_KEY"):
        try:
            return OpenAICompatibleLLM()
        except Exception as e:
            log.warning("LLM init failed, falling back to rule-based: %s", e)
    return RuleBasedLLM()

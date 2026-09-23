"""OpenRouter Client for Free LLM Models.

Supports OpenRouter free models including:
- meta-llama/llama-3.3-70b-instruct:free
- google/gemini-2.0-flash-exp:free
- deepseek/deepseek-r1:free
- qwen/qwen-2.5-72b-instruct:free
- mistralai/mistral-7b-instruct:free

Provides seamless LangChain/LangGraph/OpenAI integration with resilient fallback.
"""

from __future__ import annotations

import os
import logging
from typing import Any, Dict, List, Optional
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("jeevanos.llm")


class OpenRouterClient:
    """Manages LLM completions via OpenRouter's free and commercial models."""

    DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"
    DEFAULT_MODEL = "meta-llama/llama-3.3-70b-instruct:free"

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY", "")
        self.base_url = base_url or os.getenv("OPENROUTER_BASE_URL", self.DEFAULT_BASE_URL)
        self.model = model or os.getenv("OPENROUTER_MODEL", self.DEFAULT_MODEL)
        self._openai_client = None

    @property
    def is_configured(self) -> bool:
        """Returns True if a valid API key has been supplied."""
        return bool(self.api_key and self.api_key.strip() and not self.api_key.startswith("your_"))

    def get_openai_client(self):
        """Initializes OpenAI client targeting OpenRouter."""
        if self._openai_client is None:
            from openai import OpenAI
            self._openai_client = OpenAI(
                base_url=self.base_url,
                api_key=self.api_key or "dummy_key",
                default_headers={
                    "HTTP-Referer": "https://github.com/ashishpatel26/500-AI-Agents-Projects",
                    "X-Title": "JeevanOS Build For Billions",
                }
            )
        return self._openai_client

    def get_langchain_chat_model(self, temperature: float = 0.2):
        """Returns LangChain ChatOpenAI configured for OpenRouter."""
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=self.model,
            openai_api_key=self.api_key or "dummy_key",
            openai_api_base=self.base_url,
            temperature=temperature,
            default_headers={
                "HTTP-Referer": "https://github.com/ashishpatel26/500-AI-Agents-Projects",
                "X-Title": "JeevanOS Build For Billions",
            }
        )

    def generate_chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: int = 1000,
    ) -> Dict[str, Any]:
        """Calls OpenRouter completion API if configured; provides verified fallback otherwise."""
        target_model = model or self.model

        if not self.is_configured:
            return {
                "source": "verified_rule_engine",
                "model": target_model,
                "content": "API key not configured in .env; utilizing verified rule-based reasoning engine.",
                "is_fallback": True,
            }

        try:
            client = self.get_openai_client()
            resp = client.chat.completions.create(
                model=target_model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            content = resp.choices[0].message.content
            return {
                "source": "openrouter_llm",
                "model": target_model,
                "content": content,
                "is_fallback": False,
            }
        except Exception as e:
            logger.warning(f"OpenRouter API error (falling back to verified engine): {e}")
            return {
                "source": "verified_rule_engine",
                "model": target_model,
                "content": f"OpenRouter call failed: {str(e)}. Operating with verified fallback.",
                "is_fallback": True,
            }


_client_instance: Optional[OpenRouterClient] = None


def get_llm_client() -> OpenRouterClient:
    global _client_instance
    if _client_instance is None:
        _client_instance = OpenRouterClient()
    return _client_instance

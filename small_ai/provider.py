import json
import os
from typing import Any, Dict, List, Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ProviderError(Exception):
    """Raised when the configured chat provider cannot serve a request."""


class ChatProvider:
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
    ) -> None:
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.base_url = (
            base_url or os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
        ).rstrip("/")
        self.model = model or os.environ.get("SMALL_AI_MODEL", "gpt-4o-mini")

    def complete(self, messages: List[Dict[str, str]]) -> str:
        if not self.api_key:
            raise ProviderError(
                "OPENAI_API_KEY is not set. Add an API key for your OpenAI-compatible provider."
            )
        payload = json.dumps({"model": self.model, "messages": messages}).encode("utf-8")
        request = Request(
            self.base_url + "/chat/completions",
            data=payload,
            headers={
                "Authorization": "Bearer " + self.api_key,
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=60) as response:
                result: Any = json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            raise ProviderError(
                "Chat provider returned HTTP {}.".format(error.code)
            ) from error
        except (URLError, TimeoutError, OSError) as error:
            raise ProviderError("Could not reach chat provider: {}".format(error)) from error
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ProviderError("Chat provider returned an invalid response.") from error

        try:
            content = result["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise ProviderError("Chat provider response is missing message content.") from error
        if not isinstance(content, str) or not content.strip():
            raise ProviderError("Chat provider returned an empty message.")
        return content.strip()

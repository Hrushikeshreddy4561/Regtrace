import json
import logging
import time
from os import environ
from typing import Generic, Sequence, TypeVar

import httpx
from dotenv import load_dotenv
from pydantic import BaseModel, ValidationError


logger = logging.getLogger(__name__)
ModelT = TypeVar("ModelT", bound=BaseModel)


class OllamaCallError(RuntimeError):
    """Raised when Ollama cannot produce a valid model response."""


class OllamaLLM(Generic[ModelT]):
    """Typed JSON wrapper around the local Ollama chat API."""

    def __init__(
        self,
        response_model: type[ModelT],
        *,
        model: str | None = None,
        host: str | None = None,
        timeout_seconds: float = 60.0,
        max_retries: int = 2,
        client: httpx.Client | None = None,
    ) -> None:
        load_dotenv()
        self.response_model = response_model
        self.model = model or environ.get("OLLAMA_MODEL")
        self.host = (host or environ.get("OLLAMA_HOST", "http://localhost:11434")).rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self._owns_client = client is None
        self._client = client or httpx.Client(timeout=timeout_seconds)

        if not self.model:
            raise ValueError("OLLAMA_MODEL is required; set it in .env")
        if max_retries < 0:
            raise ValueError("max_retries must be zero or greater")

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def generate(self, messages: Sequence[dict[str, str]]) -> ModelT:
        """Generate a typed JSON response with temperature 0."""
        call_started = time.monotonic()
        logger.info(
            "Ollama call started model=%s host=%s message_count=%d",
            self.model,
            self.host,
            len(messages),
        )

        payload = {
            "model": self.model,
            "messages": list(messages),
            "stream": False,
            "format": "json",
            "options": {"temperature": 0},
        }

        last_error: Exception | None = None
        for attempt in range(1, self.max_retries + 2):
            try:
                response = self._client.post(
                    f"{self.host}/api/chat",
                    json=payload,
                )
                response.raise_for_status()
                parsed = self._parse_response(response)
                elapsed_ms = round((time.monotonic() - call_started) * 1000, 2)
                logger.info(
                    "Ollama call succeeded model=%s attempt=%d duration_ms=%.2f",
                    self.model,
                    attempt,
                    elapsed_ms,
                )
                return parsed
            except (httpx.HTTPError, json.JSONDecodeError, ValidationError, ValueError) as exc:
                last_error = exc
                should_retry = attempt <= self.max_retries
                logger.warning(
                    "Ollama call failed model=%s attempt=%d retry=%s error=%s",
                    self.model,
                    attempt,
                    should_retry,
                    exc,
                )
                if should_retry:
                    time.sleep(min(2 ** (attempt - 1), 2))

        elapsed_ms = round((time.monotonic() - call_started) * 1000, 2)
        logger.error(
            "Ollama call exhausted model=%s attempts=%d duration_ms=%.2f error=%s",
            self.model,
            self.max_retries + 1,
            elapsed_ms,
            last_error,
        )
        raise OllamaCallError(
            f"Ollama call failed after {self.max_retries + 1} attempts"
        ) from last_error

    def _parse_response(self, response: httpx.Response) -> ModelT:
        envelope = response.json()
        if not isinstance(envelope, dict):
            raise ValueError("Ollama response envelope must be a JSON object")

        message = envelope.get("message")
        if not isinstance(message, dict) or not isinstance(message.get("content"), str):
            raise ValueError("Ollama response is missing message.content")

        content = message["content"].strip()
        return self.response_model.model_validate_json(content)

    def __enter__(self) -> "OllamaLLM[ModelT]":
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

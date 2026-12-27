import httpx
from pydantic import BaseModel

from src.regtrace.core.llm import OllamaCallError, OllamaLLM


class SmokeOutput(BaseModel):
    answer: str


def test_generate_returns_valid_pydantic_json() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/chat"
        assert request.read()
        return httpx.Response(
            200,
            json={"message": {"role": "assistant", "content": '{"answer":"ok"}'}},
        )

    client = httpx.Client(transport=httpx.MockTransport(handler))
    llm = OllamaLLM(
        SmokeOutput,
        model="test-model",
        host="http://ollama.test",
        client=client,
    )

    result = llm.generate([{"role": "user", "content": "Say ok"}])

    assert result == SmokeOutput(answer="ok")
    client.close()


def test_generate_retries_then_reports_failure() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, json={"error": "unavailable"})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    llm = OllamaLLM(
        SmokeOutput,
        model="test-model",
        host="http://ollama.test",
        max_retries=1,
        client=client,
    )

    try:
        llm.generate([{"role": "user", "content": "Say ok"}])
    except OllamaCallError:
        pass
    else:
        raise AssertionError("Expected OllamaCallError")

    client.close()

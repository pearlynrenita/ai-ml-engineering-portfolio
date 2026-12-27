
"""Generate grounded banking answers using Azure OpenAI."""

import os
import time
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from azure.identity import (
    DefaultAzureCredential,
    get_bearer_token_provider,
)
from openai import AzureOpenAI


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass
class LLMResponse:
    """Represent a generated answer and usage statistics."""

    answer: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    finish_reason: str
    latency_ms: float


class LLMService:
    """Reusable Azure OpenAI chat completion service."""

    def __init__(self):

        self.endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")

        self.api_version = os.getenv(
            "AZURE_OPENAI_API_VERSION"
        )

        self.deployment = os.getenv(
            "AZURE_OPENAI_CHAT_DEPLOYMENT"
        )

        self.temperature = float(
            os.getenv("TEMPERATURE", "0.1")
        )

        self.max_output_tokens = int(
            os.getenv("MAX_OUTPUT_TOKENS", "1000")
        )

        if not all([
            self.endpoint,
            self.api_version,
            self.deployment,
        ]):
            raise ValueError(
                "Azure OpenAI chat configuration is missing."
            )

        # Passwordless Azure authentication
        self.credential = DefaultAzureCredential()

        token_provider = get_bearer_token_provider(
            self.credential,
            "https://cognitiveservices.azure.com/.default",
        )

        self.client = AzureOpenAI(
            azure_endpoint=self.endpoint,
            api_version=self.api_version,
            azure_ad_token_provider=token_provider,
            timeout=float(
                os.getenv("REQUEST_TIMEOUT_SECONDS", "30")
            ),
            max_retries=int(
                os.getenv("MAX_RETRIES", "3")
            ),
        )

    def generate(
        self,
        messages: list[dict[str, str]],
    ) -> LLMResponse:
        """Generate an answer from the supplied messages."""

        if not messages:
            raise ValueError("Prompt messages cannot be empty.")

        start_time = time.perf_counter()

        response = self.client.chat.completions.create(
            model=self.deployment,
            messages=messages,
            temperature=self.temperature,
            max_tokens=self.max_output_tokens,
        )

        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

        if not response.choices:
            raise RuntimeError(
                "No completion returned by Azure OpenAI."
            )

        choice = response.choices[0]

        # Reject incomplete or filtered responses
        if choice.finish_reason != "stop":
            raise RuntimeError(
                f"Incomplete LLM response: "
                f"{choice.finish_reason}"
            )

        answer = (choice.message.content or "").strip()

        if not answer:
            raise RuntimeError(
                "Azure OpenAI returned an empty answer."
            )

        usage = response.usage

        if usage is None:
            raise RuntimeError(
                "LLM token usage statistics are unavailable."
            )

        return LLMResponse(
            answer=answer,
            model=response.model,
            prompt_tokens=usage.prompt_tokens,
            completion_tokens=usage.completion_tokens,
            total_tokens=usage.total_tokens,
            finish_reason=choice.finish_reason,
            latency_ms=round(latency_ms, 2),
        )

    def close(self):
        """Release Azure client resources."""

        self.client.close()
        self.credential.close()

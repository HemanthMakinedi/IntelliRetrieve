import os
from typing import Optional
from openai import OpenAI, OpenAIError
from app.core.config import settings
from app.core.logging import logger

class LLMNotConfiguredError(Exception):
    """Raised when LLM provider or API key is not configured."""
    pass

class LLMServiceError(Exception):
    """Raised when an LLM API call fails."""
    pass

class LLMService:
    """Configurable OpenAI / OpenAI-compatible / Gemini LLM Client."""

    def __init__(self):
        self.provider = settings.LLM_PROVIDER.lower() if settings.LLM_PROVIDER else "openai"
        self.api_key = (
            settings.GEMINI_API_KEY
            or os.getenv("GEMINI_API_KEY", "")
            or settings.OPENAI_API_KEY
            or os.getenv("OPENAI_API_KEY", "")
        ).strip()
        
        self.base_url = (settings.OPENAI_BASE_URL or os.getenv("OPENAI_BASE_URL", "")).strip()
        self.model = settings.LLM_MODEL or "gpt-4o-mini"
        
        # Auto-configure Gemini OpenAI compatibility endpoint if Gemini key or provider is present
        if self.api_key and (self.provider == "gemini" or self.api_key.startswith("AQ.") or self.api_key.startswith("AIza")):
            if not self.base_url:
                self.base_url = "https://generativelanguage.googleapis.com/v1beta/openai/"
            if self.model in ("gpt-4o-mini", "gemini-2.5-flash", "gemini-1.5-flash"):
                self.model = "gemini-3.6-flash"
            self.provider = "gemini"

    def is_configured(self) -> bool:
        """Check if LLM configuration has API key or valid custom base URL."""
        if self.api_key and self.api_key.strip():
            return True
        if self.base_url and self.base_url.strip():
            return True
        return False

    def generate_answer(self, system_prompt: str, user_message: str) -> str:
        """Call LLM completion API and return generated text answer."""
        if not self.is_configured():
            raise LLMNotConfiguredError(
                "LLM provider is not configured. Please configure the LLM environment variables."
            )

        try:
            client_args = {}
            if self.api_key:
                client_args["api_key"] = self.api_key
            if self.base_url:
                client_args["base_url"] = self.base_url

            client = OpenAI(**client_args)

            logger.info(f"Invoking LLM provider='{self.provider}' model='{self.model}'")
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.1,
                max_tokens=800
            )

            answer = response.choices[0].message.content.strip()
            return answer

        except OpenAIError as e:
            logger.error(f"OpenAI API call failed: {str(e)}")
            raise LLMServiceError(f"LLM generation failed: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in LLM generation: {str(e)}")
            raise LLMServiceError(f"LLM generation error: {str(e)}")

_llm_service_instance = None

def get_llm_service() -> LLMService:
    global _llm_service_instance
    if _llm_service_instance is None:
        _llm_service_instance = LLMService()
    return _llm_service_instance

"""Runtime settings, read from environment variables."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    legacy_api_url: str
    legacy_api_key: str
    legacy_timeout: float


def load_settings() -> Settings:
    return Settings(
        legacy_api_url=os.getenv("LEGACY_API_URL", "http://localhost:3000"),
        legacy_api_key=os.getenv("LEGACY_API_KEY", "dev-legacy-key"),
        legacy_timeout=float(os.getenv("LEGACY_TIMEOUT", "5")),
    )

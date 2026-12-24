"""Runtime settings for The Christian Project."""

from __future__ import annotations

import os


# OpenAI generation defaults
MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "1024"))
TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.7"))

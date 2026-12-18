"""Which Claude model the calls use."""

from typing import Literal

from anthropic.types import AnthropicBetaParam

MODEL = "claude-opus-5-5"
"""The model of the eval's judge and of the call that reads CBO's estimate, and
the agent's unless the caller names another."""

BETAS: list[AnthropicBetaParam] = ["server-side-fallback-2026-07-01"]
"""The beta that has the API re-run a request Claude declines on a fallback
model. The calls pass both this and `FALLBACKS`."""

FALLBACKS: Literal["default"] = "default"
"""The fallback model the API re-runs a request Claude declines on. The calls
pass both this and `BETAS`."""

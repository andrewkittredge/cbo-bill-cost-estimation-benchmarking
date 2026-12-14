"""Which Claude model the calls use."""

from typing import Literal

from anthropic.types import AnthropicBetaParam

# The model of the eval's judge and of the call that reads CBO's estimate,
# and the agent's unless the caller names another.
MODEL = "claude-opus-5-5"
# If Claude declines a request, the API re-runs it on a fallback model. The
# calls pass both of these.
BETAS: list[AnthropicBetaParam] = ["server-side-fallback-2026-07-01"]
FALLBACKS: Literal["default"] = "default"

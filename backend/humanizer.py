from dataclasses import dataclass


@dataclass(frozen=True)
class Input:
    text: str
    prior_draft: str | None


@dataclass(frozen=True)
class Output:
    rewrite_indicators: list[str]
    confidence: float | None
    limitations: list[str]


def run(request: Input) -> Output:
    return Output([],None,["Rewriting detection is unavailable."])

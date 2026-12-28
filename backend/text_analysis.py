from dataclasses import dataclass


@dataclass(frozen=True)
class Input:
    text: str


@dataclass(frozen=True)
class Output:
    sentence_lengths: list[int]
    variation: float | None
    ai_confidence: float | None
    evidence: list[str]


def run(request: Input) -> Output:
    import re, statistics
    from .similarity import TOKEN
    counts = [len(TOKEN.findall(p)) for p in re.split(r"[.!?]+",request.text)]
    counts = [x for x in counts if x]
    variation = int(100*statistics.pstdev(counts)/statistics.mean(counts)+.5) if len(counts)>=5 else None
    return Output(counts,variation,None,["Sentence lengths are descriptive only."])

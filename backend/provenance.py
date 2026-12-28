from dataclasses import dataclass


@dataclass(frozen=True)
class Input:
    submission: str
    revisions: list[str]


@dataclass(frozen=True)
class Output:
    draft_overlap: float | None
    attribution: str
    evidence: list[str]


def run(request: Input) -> Output:
    from . import similarity
    sources = {str(i):text for i,text in enumerate(request.revisions)}
    score = similarity.run(similarity.Input(request.submission,sources)).overlap_percent if sources else None
    return Output(score,"Unverified draft",list(sources))

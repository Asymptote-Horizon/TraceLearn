from dataclasses import dataclass


@dataclass(frozen=True)
class Input:
    submission_id: str
    results: dict[str,object]


@dataclass(frozen=True)
class Output:
    findings: list[dict[str,object]]
    methods: list[str]
    limitations: list[str]


def run(request: Input) -> Output:
    return Output([request.results],["Unique coverage by five-token sequences"],["Shared wording does not establish authorship."])

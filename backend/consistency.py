from dataclasses import dataclass


@dataclass(frozen=True)
class Input:
    claims: list[str]
    supporting_text: str


@dataclass(frozen=True)
class Output:
    conflicts: list[str]
    unchecked: list[str]


def run(request: Input) -> Output:
    from . import report_analysis
    old = report_analysis.run(report_analysis.Input(request.supporting_text,[0])).claims
    return Output([], [x for x in request.claims if x not in old])

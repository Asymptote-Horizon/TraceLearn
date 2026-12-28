from dataclasses import dataclass


@dataclass(frozen=True)
class Input:
    code: str
    language: str


@dataclass(frozen=True)
class Output:
    symbols: list[str]
    matched_lines: list[int]
    limitations: list[str]


def run(request: Input) -> Output:
    import re
    symbols = re.findall(r"\b(?:def|function|class|void|int|double|float|boolean)\s+(\w+)",request.code)
    return Output(symbols,[],["Keyword matching only. Code was not executed."])

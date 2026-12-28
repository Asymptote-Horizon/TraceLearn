from dataclasses import dataclass


@dataclass(frozen=True)
class Input:
    text: str
    page_offsets: list[int]


@dataclass(frozen=True)
class Output:
    sections: list[str]
    claims: list[str]
    citations: list[str]


def run(request: Input) -> Output:
    import re
    sections = re.findall(r"(?m)^#{1,6}\s+(.+)$",request.text)
    claims = re.findall(r"\b\d+(?:\.\d+)?\s*(?:%|ms\b|seconds?\b|samples?\b|rows?\b|vertices\b|nodes?\b)",request.text,re.I)
    return Output(sections,claims,re.findall(r"\[\d+\]",request.text))

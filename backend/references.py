from dataclasses import dataclass


@dataclass(frozen=True)
class Input:
    name: str
    text: str
    permitted: bool


@dataclass(frozen=True)
class Output:
    reference_id: str
    indexed_tokens: int


def run(request: Input) -> Output:
    from uuid import uuid4
    from .similarity import TOKEN
    return Output(uuid4().hex,len(TOKEN.findall(request.text)))

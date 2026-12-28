from dataclasses import dataclass


@dataclass(frozen=True)
class Input:
    submission_id: str
    passage: str
    answer: str | None


@dataclass(frozen=True)
class Output:
    question: str
    follow_up: str | None
    review_required: bool


def run(request: Input) -> Output:
    question = f'Explain “{request.passage[:110]}” using a new example. When might this reasoning fail?'
    return Output(question,None,True)

from dataclasses import dataclass


@dataclass(frozen=True)
class Input:
    submission_id: str
    faculty_id: str
    action: str
    rationale: str


@dataclass(frozen=True)
class Output:
    status: str
    event_id: str


def run(request: Input) -> Output:
    from uuid import uuid4
    return Output("Awaiting response" if request.action=="Question" else request.action,uuid4().hex)

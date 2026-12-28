from dataclasses import dataclass


@dataclass(frozen=True)
class Input:
    submission_id: str
    student_id: str
    grounds: str


@dataclass(frozen=True)
class Output:
    appeal_id: str
    status: str


def run(request: Input) -> Output:
    from uuid import uuid4
    return Output(uuid4().hex,"Appealed")

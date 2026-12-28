from dataclasses import dataclass


@dataclass(frozen=True)
class Input:
    institute_id: str
    role: str
    user_id: str


@dataclass(frozen=True)
class Output:
    counts: dict[str,int]
    rows: list[dict[str,object]]


def run(request: Input, rows: list[dict]) -> Output:
    from collections import Counter
    visible = [r for r in rows if request.role=="faculty" or r["owner"]==request.user_id]
    return Output(dict(Counter(r["status"] for r in visible)),visible)

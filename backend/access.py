from dataclasses import dataclass


@dataclass(frozen=True)
class Input:
    institute: str
    profile_id: str


@dataclass(frozen=True)
class Output:
    role: str
    permitted_actions: list[str]


def run(request: Input) -> Output:
    return Output(request.profile_id, ["review","import"] if request.profile_id=="faculty" else ["submit","respond","appeal"])

from dataclasses import dataclass


@dataclass(frozen=True)
class Input:
    policy_text: str
    declaration: str | None


@dataclass(frozen=True)
class Output:
    review_needed: bool
    rationale: str


def run(request: Input) -> Output:
    if not request.declaration:
        return Output(True,"Missing declaration. Ask the student to confirm whether AI was used.")
    return Output(True,"Disclosure provided. Verify scope against the policy.")

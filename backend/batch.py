from dataclasses import dataclass


@dataclass(frozen=True)
class Input:
    files: list[bytes]
    filenames: list[str]


@dataclass(frozen=True)
class Output:
    submission_ids: list[str]
    failures: dict[str,str]


def run(request: Input, start: int = 1) -> Output:
    failures = {str(i):"Empty input" for i,x in enumerate(request.files) if not x.strip()}
    return Output([str(start+i) for i in range(len(request.files))],failures)

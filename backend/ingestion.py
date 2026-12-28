from dataclasses import dataclass


@dataclass(frozen=True)
class Input:
    filename: str
    content: bytes


@dataclass(frozen=True)
class Output:
    text: str
    page_offsets: list[int]
    needs_ocr: bool


def run(request: Input) -> Output:
    # PDF.js sends extracted text, never a binary PDF.
    text = request.content.decode("utf8").strip()
    return Output(text,[0],not text)

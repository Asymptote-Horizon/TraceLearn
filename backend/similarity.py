"""Exact five-token coverage with Unicode tokenisation."""
from dataclasses import dataclass
from collections import defaultdict
import regex

TOKEN = regex.compile(r"[\p{L}\p{M}\p{N}_]+")


@dataclass(frozen=True)
class Input:
    text: str
    sources: dict[str, str]


@dataclass(frozen=True)
class Output:
    total_tokens: int
    covered_positions: list[int]
    overlap_percent: int | None
    matches: dict[str, list[int]]


def grams(tokens):
    for i in range(len(tokens)-4):
        yield tuple(tokens[i:i+5])


def run(request: Input) -> Output:
    words = TOKEN.findall(request.text.lower())
    positions = defaultdict(list)
    for i, gram in enumerate(grams(words)):
        positions[gram].append(i)
    covered, matches = set(), {}
    for name, text in request.sources.items():
        found = set()
        for gram in set(grams(TOKEN.findall(text.lower()))):
            for start in positions.get(gram, ()):
                found.update(range(start, start+5))
        if found:
            matches[name] = sorted(found)
            covered.update(found)
    n = len(words)
    return Output(n, sorted(covered), int(100*len(covered)/n + .5) if n >= 5 else None, matches)


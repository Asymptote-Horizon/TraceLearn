"""Offline holdout evaluation runner for backend.humanizer.

Reports raw counts only. Never prints percentages, probabilities, or authorship claims.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend import humanizer  # noqa: E402

DEFAULT_DIR = Path(__file__).resolve().parent / "humanizer_holdout"
TEXT_SUFFIXES = {".txt", ".md"}


def _list_files(folder: Path) -> list[Path]:
    if not folder.is_dir():
        return []
    return sorted(
        p for p in folder.iterdir()
        if p.is_file() and p.suffix.lower() in TEXT_SUFFIXES and p.name.lower() != "readme.md"
    )


def evaluate(base_dir: Path = DEFAULT_DIR) -> dict:
    """Evaluate human/ and tool/ subfolders and return raw counts."""
    human_files = _list_files(base_dir / "human")
    tool_files = _list_files(base_dir / "tool")

    human_counts = {"tested": len(human_files), "flagged": 0, "insufficient": 0}
    for path in human_files:
        result = humanizer.run(humanizer.Input(path.read_text(encoding="utf-8"), None))
        if result.level in ("low", "medium"):
            human_counts["flagged"] += 1
        elif result.level == "insufficient":
            human_counts["insufficient"] += 1

    tool_counts = {"tested": len(tool_files), "flagged": 0, "missed": 0, "insufficient": 0}
    for path in tool_files:
        result = humanizer.run(humanizer.Input(path.read_text(encoding="utf-8"), None))
        if result.level in ("low", "medium"):
            tool_counts["flagged"] += 1
        elif result.level == "none":
            tool_counts["missed"] += 1
        elif result.level == "insufficient":
            tool_counts["insufficient"] += 1

    return {
        "texts_tested": len(human_files) + len(tool_files),
        "human": human_counts,
        "tool": tool_counts,
    }


def format_report(summary: dict) -> str:
    human = summary["human"]
    tool = summary["tool"]
    human_empty = human["tested"] == 0
    tool_empty = tool["tested"] == 0
    total_insufficient = human["insufficient"] + tool["insufficient"]
    lines = [
        f"Texts tested: {summary['texts_tested']}",
        f"Flagged in human/ (false alarms): {'unavailable' if human_empty else human['flagged']}",
        f"Flagged in tool/ (caught): {'unavailable' if tool_empty else tool['flagged']}",
        f"Missed in tool/: {'unavailable' if tool_empty else tool['missed']}",
        f"Insufficient: {'unavailable' if summary['texts_tested'] == 0 else total_insufficient}",
    ]
    return "\n".join(lines)


def main() -> None:
    print(format_report(evaluate(DEFAULT_DIR)))


if __name__ == "__main__":
    main()

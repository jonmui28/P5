"""Build the factory's P5 history packet from its numbered reports and archive."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
NUMBERED_REPORT = re.compile(r"^(\d{4})-.+\.md$")
STATUS = re.compile(r"^- Status: `([^`]+)`", re.MULTILINE)
EXCERPT_LENGTH = 950


def excerpt(report):
    """Use the report's opening evidence while omitting numbering boilerplate."""
    paragraphs = []
    for block in re.split(r"\n\s*\n", report.strip()):
        lines = [
            line for line in block.splitlines()
            if not line.startswith((
                "#", "- Experiment number:", "- Experiment key:", "- Status:",
                "- GitHub issue", "- [Original report]", "- Original report",
                "Numbering provenance:", "Original publication record:", "Original record SHA-256:",
                "This record is a build/diagnostic", "![", "|", "<!--",
            ))
        ]
        if lines:
            paragraphs.append(" ".join(" ".join(lines).split()))
        if sum(len(p) for p in paragraphs) >= EXCERPT_LENGTH:
            break
    preview = " ".join(paragraphs)
    if len(preview) > EXCERPT_LENGTH:
        return preview[:EXCERPT_LENGTH].rsplit(" ", 1)[0] + "…"
    return preview


def history(root):
    catalog = root / "experiments"
    indexed = json.loads((catalog / "index.json").read_text(encoding="utf-8-sig"))["experiments"]
    index_rows = {row["report"]: row for row in indexed}
    evidence = []
    numbers = set()
    filenames = set()
    for path in sorted(catalog.glob("[0-9][0-9][0-9][0-9]-*.md")):
        match = NUMBERED_REPORT.fullmatch(path.name)
        if match is None:
            raise ValueError(f"Unexpected numbered report filename: {path.name}")
        number = int(match[1])
        if number in numbers:
            raise ValueError(f"Multiple reports use experiment number {number}.")
        numbers.add(number)
        filenames.add(path.name)
        text = path.read_text(encoding="utf-8-sig")
        metadata = index_rows.get(path.name, {})
        title = next((line.removeprefix("# ") for line in text.splitlines() if line.startswith("# ")), path.stem)
        status = STATUS.search(text)
        evidence.append({
            "id": f"p5-experiment-{number:04d}",
            "kind": "comparison",
            "details": {
                "number": number,
                "title": title,
                "status": metadata.get("status", status[1] if status else "see report"),
                "report": path.relative_to(root).as_posix(),
                "report_text_sha256": sha256(text.encode("utf-8")).hexdigest(),
                "report_excerpt": excerpt(text),
            },
        })
    missing = {name for name, row in index_rows.items() if row.get("status") != "reserved"} - filenames
    if missing:
        raise ValueError(f"Published index entries are missing reports: {', '.join(sorted(missing))}")
    if not evidence:
        raise ValueError("No numbered P5 reports were found.")

    unnumbered = root / "experiment_history.md"
    evidence.append({
        "id": "p5-project-experiment-history",
        "kind": "diagnostic",
        "details": {
            "title": "P5 project history, including earlier unnumbered work",
            "report": unnumbered.name,
            "record": unnumbered.read_text(encoding="utf-8-sig"),
        },
    })
    return evidence


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the stored packet matches the records.")
    options = parser.parse_args()
    evidence = history(ROOT)
    output = ROOT / "research-evidence.json"
    payload = json.dumps(evidence, indent=2, ensure_ascii=False) + "\n"
    if options.check:
        if not output.is_file() or output.read_text(encoding="utf-8") != payload:
            raise SystemExit("The P5 history packet is out of date. Run this script without --check.")
    else:
        output.write_text(payload, encoding="utf-8", newline="\n")
    print(f"History packet covers {len(evidence) - 1} numbered P5 experiments and the project narrative.")


if __name__ == "__main__":
    main()

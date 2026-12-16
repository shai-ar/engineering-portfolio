"""List or run the offline engineering workshops from the repository root."""
import argparse
import doctest
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent


def core_tracks():
    """Resolve the required curriculum without renumbering earlier exercises."""
    for row in (ROOT / "core.tsv").read_text().splitlines():
        subject, quota, ranges = row.split("\t")
        ids = []
        for span in ranges.split():
            first, last = map(int, span.split("-"))
            ids.extend(f"{i:03}" for i in range(first, last + 1))
        yield subject, int(quota), ids


def catalog():
    # Keep the original exercises and their existing assertions as the source of truth.
    for row in (ROOT / "existing.tsv").read_text().splitlines():
        number, title, target = row.split("\t")
        yield number, title, target, None
    for path in sorted(ROOT.glob("[0-9]*.md")):
        for section in path.read_text().split("\n## ")[1:]:
            heading, body = section.split("\n", 1)
            number, title = heading.split(" ", 1)
            yield number, title, path, body


def suite(rows):
    tests = unittest.TestSuite()
    for number, title, target, body in rows:
        if body is None:
            case = unittest.defaultTestLoader.loadTestsFromName(target)
            if case.countTestCases() != 1:
                raise ValueError(f"{target} must resolve to one test")
        else:
            example = doctest.DocTestParser().get_doctest(
                body, {}, f"{number} {title}", str(target), 0)
            if not any(step.want for step in example.examples):
                raise ValueError(f"{number} has no checked output")
            case = doctest.DocTestCase(example)
        tests.addTest(case)
    return tests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", help="three-digit ID, list, core, or all")
    name = parser.parse_args().lesson
    sys.path.insert(0, str(ROOT.parent.parent / "tests"))
    rows = list(catalog())
    if name == "list":
        for number, title, *_ in rows:
            print(number, title)
        return
    if name == "core":
        by_id = {row[0]: row for row in rows}
        selected = [by_id[i] for _, _, ids in core_tracks() for i in ids]
    else:
        selected = [row for row in rows if name in ("all", row[0])]
    if not selected:
        parser.error("unknown ID, use list to see available lessons")
    if name not in ("all", "core"):
        number, title, target, body = selected[0]
        print(number, title, body or target, sep="\n", flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite(selected))
    return int(not result.wasSuccessful() or bool(result.skipped))


if __name__ == "__main__":
    sys.exit(main())

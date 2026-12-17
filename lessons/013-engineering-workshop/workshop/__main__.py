"""List or run the offline engineering workshops from the repository root."""
import argparse
import doctest
from pathlib import Path
import sys
import unittest

from .modules import load_modules

ROOT = Path(__file__).resolve().parents[1]
TRACKS = {
    "fundamentals": ("182", "251"),
    "ai-essentials": ("252", "263"),
}


def core_tracks():
    """Resolve the required curriculum without renumbering earlier exercises."""
    for module in load_modules().values():
        yield module.title, len(module.ids), list(module.ids)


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
    parser.add_argument("lesson", help="exercise ID, module code, list, modules, "
                        + ", ".join(TRACKS) + ", core, or all")
    name = parser.parse_args().lesson
    sys.path.insert(0, str(ROOT.parent.parent / "tests"))
    rows = list(catalog())
    if name == "list":
        for number, title, *_ in rows:
            print(number, title)
        return
    modules = load_modules()
    if name == "modules":
        for module in modules.values():
            print(f"{module.label} ({len(module.ids)} exercises)")
        return
    if name in TRACKS:
        first, last = TRACKS[name]
        selected = [row for row in rows if first <= row[0] <= last]
    elif name == "core" or name in modules:
        groups = modules.values() if name == "core" else [modules[name]]
        by_id = {row[0]: row for row in rows}
        selected = [by_id[i] for module in groups for i in module.ids]
    else:
        selected = [row for row in rows if name in ("all", row[0])]
    if not selected:
        parser.error("unknown ID, use list to see available lessons")
    if name == selected[0][0]:
        number, title, target, body = selected[0]
        print(number, title, body or target, sep="\n", flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite(selected))
    return int(not result.wasSuccessful() or bool(result.skipped))


if __name__ == "__main__":
    sys.exit(main())

"""Run a project's worked example from the portfolio root."""
import argparse
import doctest
from pathlib import Path
import re
import sys

ROOT = Path(__file__).parent
NAME = re.compile(r"([0-9]{3})-[a-z0-9]+(?:-[a-z0-9]+)*")


def projects(root=ROOT):
    """Use the published guides as the project inventory."""
    result = {}
    for folder in sorted(root.iterdir()):
        if not folder.is_dir() or folder.name.startswith((".", "__")):
            continue
        # Pulling the rename can leave an untracked bytecode cache in the old path.
        if (folder / "__pycache__").is_dir() and all(
                item.name == "__pycache__" for item in folder.iterdir()):
            continue
        match = NAME.fullmatch(folder.name)
        if not match:
            raise ValueError(f"Expected NNN-topic directory, found {folder.name}")
        code = "P" + match[1]
        if code in result:
            raise ValueError(f"Duplicate project code {code}")
        path = folder / "README.md"
        text = path.read_text(encoding="utf-8")
        heading = text.partition("\n")[0]
        if not heading.startswith(f"# {code} · ") or not heading.split(" · ", 1)[1].strip():
            raise ValueError(f"{path} needs a {code} title")
        result[code] = (path, heading[2:], text)
    return result


def example(path, label, text):
    blocks = list(re.finditer(r"^```pycon\n(.*?)^```$", text, re.M | re.S))
    if len(blocks) != 1:
        raise ValueError(f"{path} needs one pycon example")
    block = blocks[0]
    test = doctest.DocTestParser().get_doctest(
        block[1], {}, label, str(path), text.count("\n", 0, block.start(1)))
    if not any(step.want for step in test.examples):
        raise ValueError(f"{path} needs checked output")
    return test


def main():
    guides = projects()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=["list", "all", *guides], nargs="?", default="list")
    name = parser.parse_args().project
    if name == "list":
        for path, label, _ in guides.values():
            print(f"{label}  lessons/{path.parent.name}/")
        return 0
    runner = doctest.DocTestRunner()
    for code in guides if name == "all" else [name]:
        test = example(*guides[code])
        print(test.name)
        if name != "all":
            print(test.docstring)
        runner.run(test)
    failures, attempts = runner.summarize()
    print(f"{attempts} statements checked, {failures} failed")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())

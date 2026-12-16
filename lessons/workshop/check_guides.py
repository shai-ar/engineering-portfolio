"""Check the companion lab checkout offline against the workshop manifest."""
import argparse
from pathlib import Path
import re

from .modules import load_modules


def check(root):
    errors = []
    for module in load_modules().values():
        guides = list(root.glob(f"{module.code[1:]}-*/README.md"))
        if len(guides) != 1:
            errors.append(f"{module.code}: expected one guide, found {len(guides)}")
            continue
        guide = guides[0]
        link = f"[{module.label}]({guide.parent.name}/README.md)"
        for name in ("README.md", "LIBRARY.md", "ENGINEERING-CURRICULUM.md"):
            if (root / name).read_text().count(link) != 1:
                errors.append(f"{name}: expected one {link}")
        if module.table_row not in (root / "docs/portfolio-evidence.md").read_text().splitlines():
            errors.append(f"Evidence table mismatch for {module.code}")
        text = guide.read_text()
        examples = re.findall(r"^python -m lessons.workshop (\d{3})$", text, re.M)
        if len(examples) != 1 or examples[0] not in module.ids:
            errors.append(f"{guide}: expected one example from {module.code}")
        ranges = module.ranges.replace("-", "–").replace(" ", ", ")
        for snippet in (f"# {module.label}\n", f"python -m lessons.workshop {module.code}",
                        f"**{len(module.ids)} required exercises** · Workshop IDs {ranges}"):
            if text.count(snippet) != 1:
                errors.append(f"{guide}: expected one {snippet!r}")
    if errors:
        raise SystemExit("\n".join(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lab", type=Path)
    check(parser.parse_args().lab)

"""Read the offline curriculum shared by the runner and documentation checks."""
from dataclasses import dataclass
from pathlib import Path
import re


@dataclass(frozen=True)
class Module:
    code: str
    title: str
    ranges: str
    ids: tuple[str, ...]

    @property
    def label(self):
        return f"{self.code} · {self.title}"

    @property
    def table_row(self):
        return f"| {self.label} | {len(self.ids)} | {self.ranges.replace(' ', ', ')} |"


def load_modules(path=Path(__file__).resolve().parents[1] / "core.tsv"):
    modules = {}
    assigned = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        label, quota, ranges = line.split("\t")
        code, title = label.split(" · ", 1)
        if not re.fullmatch(r"M[0-9]{2}", code) or code in modules or not title.strip():
            raise ValueError(f"Invalid or duplicate module: {label}")
        ids = []
        for span in ranges.split():
            if not re.fullmatch(r"[0-9]{3}-[0-9]{3}", span):
                raise ValueError(f"Invalid range: {span}")
            first, last = map(int, span.split("-"))
            if not 1 <= first <= last:
                raise ValueError(f"Invalid range: {span}")
            ids.extend(f"{i:03}" for i in range(first, last + 1))
        if not ids or len(ids) != int(quota):
            raise ValueError(f"Incorrect exercise count for {code}")
        if assigned.intersection(ids) or len(set(ids)) != len(ids):
            raise ValueError(f"Repeated exercise in {code}")
        assigned.update(ids)
        modules[code] = Module(code, title, ranges, tuple(ids))
    if not modules:
        raise ValueError("Empty curriculum")
    return modules

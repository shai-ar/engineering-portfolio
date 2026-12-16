"""Render the portfolio Markdown as an offline, dependency-free website."""
import re
from html import escape
from pathlib import Path
from sys import argv

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/cases"
REPO = "https://github.com/shai-ar/engineering-portfolio/blob/main/docs"
CASE = re.compile(
    r'<a id="case-(\d{3})"></a>\n\n## \1 · (.+)\n\n(.+)\n\n'
    r'\*\*Design decision\*\* — (.+)\n\n'
    r'\*\*(Read|Rules|Bounded|Approval)\*\* — (.+)\n\n'
    r'\*\*(Observed result|Acceptance check)\*\* — (.+)'
)


def build():
    index = (SOURCE / "README.md").read_text(encoding="utf-8")
    cards = {}
    for path in SOURCE.glob("*.md"):
        if path.name == "README.md":
            continue
        text = path.read_text(encoding="utf-8")
        sector = escape(text.splitlines()[0].removeprefix("# "))
        rows = CASE.findall(text)
        if len(rows) != 10:
            raise ValueError(f"Expected ten complete cases in {path}")
        for row in rows:
            number, title, problem, design, role, limit, label, check = map(escape, row)
            anchor = f"case-{number}"
            link = f"{path.name}#{anchor}"
            if number in cards or f"[{number} · {row[1]}]({link})" not in index:
                raise ValueError(f"Duplicate or unindexed case {number}")
            if (label == "Observed result") != (number in {"001", "075"}):
                raise ValueError(f"Review evidence status for case {number}")
            delivery = ""
            if number == "075":
                delivery = ('<p><a href="https://github.com/shai-ar/engineering-portfolio/blob/'
                            'main/lessons/004-spec-driven-delivery/README.md">'
                            'Run the spec-driven delivery case</a></p>')
            cards[number] = f'''<article id="{anchor}" data-sector="{sector}" data-role="{role}">
<b>{number} / {sector}</b>
<h2>{title}</h2><p>{problem}</p>
<details><summary>{role} · Review decision</summary>
<dl><dt>Design decision</dt><dd>{design}</dd>
<dt>Authority</dt><dd>{limit}</dd>
<dt>{label}</dt><dd>{check}</dd></dl>
{delivery}<p><a href="#{anchor}">Link to case {number}</a> · <a href="{REPO}/cases/{link}">Source</a></p>
</details></article>'''
    if sorted(cards) != [f"{i:03}" for i in range(1, 91)]:
        raise ValueError("Expected cases 001 through 090")
    template = (ROOT / "site/template.html").read_text(encoding="utf-8")
    return template.replace("<!--CASES-->", "\n".join(cards[i] for i in sorted(cards)))


if __name__ == "__main__":
    Path(argv[1]).write_text(build(), encoding="utf-8")

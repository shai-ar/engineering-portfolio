"""Generate disposable review documents for P004 from the tested contract."""
import argparse
from html import escape
import json
from pathlib import Path
import re
import unittest

from scripts.verify_research_spec import GUIDE, ROOT, verify

PROJECT = "research-proposals"
DOCS = "https://github.com/shai-ar/engineering-portfolio/blob/main/"


def source(name):
    """Keep the plan's repository links usable outside the source tree."""
    text = (GUIDE / name).read_text(encoding="utf-8")

    def absolute(match):
        target = (GUIDE / match[1]).resolve().relative_to(ROOT)
        return f"]({DOCS}{target.as_posix()})"

    return re.sub(r"\]\(([^:)]+)\)", absolute, text)


def render(spec, tasks):
    title = "# Research proposals\n\n" + spec["goal"]
    context = ("Start each requirement with five credits, no prior grants and policy 2. "
               "Run examples within a requirement in order. Permission comes from the scheduler.")
    rules = []
    delta = ["## ADDED Requirements"]
    for rule in spec["requirements"]:
        rid = rule["id"]
        sentence = f"When {rule['when']}, the scheduler SHALL {rule['shall']}."
        rules.append(f"### {rid}\n\n{sentence}")
        delta.append(f"### Requirement: {rid} — {rule['when']}\n{sentence}")
        prior = []
        for i, (raw, allowed, decision, debit) in enumerate(rule["examples"], 1):
            permission = "with" if allowed else "without"
            event = f"the scheduler receives `{raw}` {permission} search permission"
            outcome = f"return `{decision}` and debit {debit} credits"
            rules.append(f"{i}. **When** {event}, **then** {outcome}.")
            setup = "a new five-credit parent under policy 2"
            if prior:
                setup += ". Previous steps in order: " + " / ".join(prior)
            delta.append(f"#### Scenario: {rid} example {i}\n- **GIVEN** {setup}\n"
                         f"- **WHEN** {event}\n- **THEN** {outcome}")
            prior.append(event)

    requirements = "\n\n".join(rules)
    examples = f"{title}\n\n{context}\n\n{requirements}"
    checklist = ["## 1. Proposal verification"]
    for index, task in enumerate(tasks, 1):
        ids = ", ".join(task["requirements"])
        checklist.append(f"- [ ] 1.{index} {task['id']} · {task['deliverable']} "
                         f"(`{task['implementation']}`). Check {ids} with `{task['test']}`.")
    work = "\n".join(checklist)
    plan = source("plan.md")
    constitution = source("constitution.md")
    feature = f"spec-kit/specs/004-{PROJECT}"
    change = f"openspec/changes/add-{PROJECT}"
    kiro = f".kiro/specs/{PROJECT}"
    return {
        "spec-kit/.specify/memory/constitution.md": constitution,
        f"{feature}/spec.md": f"""{title}

## User Scenarios & Testing

### User story 1 · Authorize a proposed search (P1)

As a scheduler operator I need to enforce the parent budget even when a worker repeats a proposal.

{context}

## Requirements

{requirements}

## Success Criteria

All example decisions and debits agree. No ordering of the tested proposals exceeds the ceiling.""",
        f"{feature}/plan.md": plan,
        f"{feature}/tasks.md": work,
        f"{change}/proposal.md": f"""## Why

{spec['goal']}

## What Changes

Validate proposed searches before invoking the existing authorization ledger.

## Capabilities

### New Capabilities

- `{PROJECT}` — Validate, authorize and account for proposed searches.

## Impact

The adapter consumes untrusted JSON. Existing scheduler callers keep their interface.""",
        f"{change}/design.md": plan,
        f"{change}/specs/{PROJECT}/spec.md": "\n\n".join(delta),
        f"{change}/tasks.md": work,
        "myspec/constitution.md": constitution,
        "myspec/requirements.md": examples,
        "myspec/solution.md": plan,
        "myspec/tasks.md": work,
        f"{kiro}/requirements.md": examples,
        f"{kiro}/design.md": plan,
        f"{kiro}/tasks.md": work,
    }


def review_page(spec, trace):
    """Render only checked outcomes. Do not copy raw input into the review UI."""
    cards = []
    for rule in spec["requirements"]:
        rid = rule["id"]
        events = [row for row in trace if row["requirement"] == rid]
        rows = "".join(
            f'<tr><th scope="row">{event["example"]}</th><td>{escape(event["decision"])}</td>'
            f'<td>{event["balance"]}</td></tr>' for event in events
        )
        cards.append(f"""<details id="{escape(rid)}">
<summary><b>{escape(rid)}</b> When {escape(rule['when'])}</summary>
<p>The scheduler shall {escape(rule['shall'])}.</p>
<table><caption>Observed decisions</caption>
<thead><tr><th>Step</th><th>Decision</th><th>Credits left</th></tr></thead>
<tbody>{rows}</tbody></table></details>""")
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Proposal review · P004</title>
<style>
* {{box-sizing:border-box}} body {{margin:auto;max-width:54rem;padding:4vw;
font:1rem/1.55 system-ui;color:#142d34;background:#f6f5f0}}
h1 {{font-size:clamp(1.7rem,5vw,2.7rem);line-height:1.15;margin:.3em 0}}
b,caption {{color:#10665c;font-weight:700}} details {{background:white;
margin:1rem 0;border:1px solid #c9d5d2;border-radius:.5rem;padding:1rem}}
summary {{cursor:pointer;font-weight:600}} summary:focus-visible {{outline:3px solid #176a9c}}
table {{width:100%;border-collapse:collapse}} caption,th,td {{text-align:left;padding:.3rem}}
th,td {{border-bottom:1px solid #dae2df}} td:last-child,th:last-child {{text-align:right}}
</style><main><b>P004 · SPECIFICATION REVIEW</b><h1>Research proposals</h1>
<p>{len(cards)} requirements · {len(trace)} checked decisions · Policy 2</p>
<p>Expand a requirement to inspect its decisions. Each starts with five synthetic credits.
Only a granted decision permits a new search. No searches were sent.</p>
{''.join(cards)}</main></html>"""


def export(destination):
    spec = json.loads((GUIDE / "requirements.json").read_text(encoding="utf-8"))
    tasks = json.loads((GUIDE / "tasks.json").read_text(encoding="utf-8"))
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), "test_research_proposals.py")
    trace = verify(spec, tasks, suite)
    files = render(spec, tasks)
    files["review.html"] = review_page(spec, trace)
    destination.mkdir(parents=True, exist_ok=False)
    for name, body in files.items():
        path = destination / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body.rstrip() + "\n", encoding="utf-8")
    return len(files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new directory outside the source tree")
    args = parser.parse_args()
    try:
        count = export(args.destination)
    except FileExistsError:
        parser.error("choose a new directory to preserve existing files")
    print(f"Generated {count} review files in {args.destination}")

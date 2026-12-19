"""Collect public portfolio metrics without third-party dependencies."""
import datetime as dt
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent
OWNER = "shai-ar"
REPOS = (
    "engineering-portfolio", "engineering-intelligence-lab",
    "appsec-engineering-lab", "devsecops-platform", "api-security-engineering",
    "llm-security-platform", "vulnerability-management",
    "enterprise-resource-allocation-architecture", "ai-engineering-research-lab",
    "open-research",
)

def api(path, **params):
    headers = {"Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28",
               "User-Agent": "portfolio-observatory"}
    if os.getenv("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    url = "https://api.github.com/" + path
    if params:
        url += "?" + urlencode(params)
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return json.load(response)

def pages(path, key=None, **params):
    for page in range(1, 101):
        data = api(path, per_page=100, page=page, **params)
        items = data[key] if key else data
        yield from items
        if len(items) < 100:
            return
    raise ValueError("Pagination limit reached")

def collect(name, cutoff):
    path = f"repos/{OWNER}/{name}"
    errors = {}
    def metric(key, fn):
        try:
            return fn()
        except (OSError, ValueError, KeyError) as exc:
            errors[key] = type(exc).__name__ + (
                f" {exc.code}" if isinstance(exc, HTTPError) else "")
            return None
    meta = metric("repository", lambda: api(path))
    if not meta or meta.get("private") or meta.get("visibility") != "public":
        return None
    def builds():
        runs = [r for r in pages(path + "/actions/runs", "workflow_runs",
                branch=meta["default_branch"], status="completed",
                created=">=" + cutoff)
                if not (name == "engineering-portfolio" and
                        r.get("path", "").split("@")[0] ==
                        ".github/workflows/portfolio-observatory.yml")]
        return {"completed": len(runs),
                "successful": sum(r["conclusion"] == "success" for r in runs)}
    def exists(filename):
        try:
            api(path + "/contents/" + filename)
            return True
        except HTTPError as exc:
            if exc.code == 404:
                return False
            raise
    def workflow_inventory():
        return [{"name": w["name"], "path": w["path"], "state": w["state"]}
                for w in pages(path + "/actions/workflows", "workflows")]
    def release_evidence():
        try:
            r = api(path + "/releases/latest")
        except HTTPError as exc:
            if exc.code == 404:
                return {"latest_release": None, "assets": []}
            raise
        return {"latest_release": r["tag_name"], "assets": [
            {"name": a["name"], "downloads": a["download_count"]}
            for a in pages(path + "/releases/" + str(r["id"]) + "/assets")]}
    return {"assurance": {"workflow_inventory": metric("workflow_inventory", workflow_inventory),
                          "release_evidence": metric("release_evidence", release_evidence),
                          "license_spdx": (meta.get("license") or {}).get("spdx_id")},
            "repository": name, "stars": meta["stargazers_count"],
            "forks": meta["forks_count"],
            "open_issues": metric("open_issues", lambda: api("search/issues",
                q=f"repo:{OWNER}/{name} is:issue is:open")["total_count"]),
            "releases_30d": metric("releases", lambda: sum(
                not r["draft"] and bool(r["published_at"]) and
                r["published_at"] >= cutoff
                for r in pages(path + "/releases"))),
            "builds_30d": metric("builds", builds),
            "documentation": {f: metric(f, lambda f=f: exists(f))
                for f in ("README.md", "LICENSE", "SECURITY.md", "CONTRIBUTING.md")},
            "coverage": None, "security_findings": None,
            "external_adoption": None, "errors": errors}

def main():
    now = dt.datetime.now(dt.timezone.utc)
    cutoff = (now - dt.timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = [r for name in REPOS if (r := collect(name, cutoff)) is not None]
    snapshot = {"schema_version": 1, "collected_at": now.isoformat(),
                "source": "GitHub REST API", "expected_repositories": len(REPOS),
                "repositories": rows}
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    (out / (now.date().isoformat() + ".json")).write_text(
        json.dumps(snapshot, indent=2) + "\n")
    lines = ["# Engineering Portfolio Observatory", "",
             f"Collected: {now.isoformat()}",
             f"Public repositories collected: {len(rows)}/{len(REPOS)}", "",
             "| Repository | Stars | Forks | Open issues | Releases (30d) | CI success (30d) |",
             "|---|---:|---:|---:|---:|---:|"]
    def fmt(v):
        return "Unavailable" if v is None else str(v)
    for r in rows:
        b = r["builds_30d"]
        rate = f'{b["successful"]}/{b["completed"]}' if b and b["completed"] else "Unavailable"
        lines.append("| " + " | ".join(map(fmt, [r["repository"], r["stars"],
            r["forks"], r["open_issues"], r["releases_30d"], rate])) + " |")
    lines += ["", "## Assurance evidence", "", "| Repository | Active workflows | License SPDX | Latest release | Release asset downloads |", "|---|---:|---|---|---:|"]
    for r in rows:
        a = r["assurance"]
        w, rel = a["workflow_inventory"], a["release_evidence"]
        vals = [r["repository"], None if w is None else sum(x["state"] == "active" for x in w), a["license_spdx"], None if rel is None else rel["latest_release"], None if rel is None or rel["latest_release"] is None else sum(x["downloads"] for x in rel["assets"])]
        lines.append("| " + " | ".join(fmt(v).replace("|", "\\|").replace("\n", " ") for v in vals) + " |")
    lines += ["", "Workflow presence is not proof of security or coverage. Release asset downloads are not registry pulls.", "Coverage, security findings and external adoption: not collected.",
              "Package baseline is a separate manual observation; see package-baseline.json."]
    (out / "report.md").write_text("\n".join(lines) + "\n")
    if not rows:
        raise SystemExit("No public repository metrics collected")

if __name__ == "__main__":
    main()

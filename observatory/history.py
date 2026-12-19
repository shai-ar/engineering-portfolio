"""Build reproducible SQLite and Markdown analytics from daily public snapshots."""
import argparse
import json
import sqlite3
from pathlib import Path

def build(root, output):
    output.mkdir(parents=True, exist_ok=True)
    db = output / "history.sqlite"
    with sqlite3.connect(db) as conn:
        conn.executescript("""
        DROP TABLE IF EXISTS observations;
        CREATE TABLE observations (
          day TEXT NOT NULL, repository TEXT NOT NULL,
          stars INTEGER, forks INTEGER, open_issues INTEGER,
          releases_30d INTEGER, ci_success INTEGER, ci_completed INTEGER,
          PRIMARY KEY(day, repository)
        );
        """)
        for path in sorted(root.glob("*.json")):
            data = json.loads(path.read_text())
            if data.get("schema_version") != 1:
                raise ValueError(f"Unsupported snapshot: {path.name}")
            day = data["collected_at"][:10]
            for r in data["repositories"]:
                b = r.get("builds_30d") or {}
                conn.execute("INSERT OR REPLACE INTO observations VALUES (?,?,?,?,?,?,?,?)",
                    (day, r["repository"], r.get("stars"), r.get("forks"),
                     r.get("open_issues"), r.get("releases_30d"),
                     b.get("successful"), b.get("completed")))
        rows = conn.execute("""
        WITH changes AS (
          SELECT *, LAG(day) OVER w AS prior_day,
            stars-LAG(stars) OVER w AS star_change,
            forks-LAG(forks) OVER w AS fork_change
          FROM observations
          WINDOW w AS (PARTITION BY repository ORDER BY day)
        )
        SELECT repository, day, prior_day, stars, star_change, forks, fork_change,
               ci_success, ci_completed
        FROM changes WHERE day=(SELECT MAX(day) FROM observations)
        ORDER BY repository
        """).fetchall()
        days = conn.execute("SELECT COUNT(DISTINCT day) FROM observations").fetchone()[0]
    lines = ["# Observatory historical report", "", f"Snapshot days: {days}", "",
             "Changes compare the latest observation with the previous available observation, not necessarily yesterday.",
             "", "| Repository | Date | Prior date | Stars | Star change | Forks | Fork change | CI successes | CI completed |",
             "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for row in rows:
        lines.append("| " + " | ".join("Unavailable" if v is None else str(v) for v in row) + " |")
    (output / "history.md").write_text("\n".join(lines) + "\n")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("snapshots", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    build(args.snapshots, args.output)

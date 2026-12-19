# Engineering Portfolio Observatory

Daily public engineering evidence, not a measure of unique users or production adoption.

Run from repository root: `python observatory/collect.py`. Set GH_TOKEN for authenticated API access. The collector uses only the Python standard library. Daily JSON snapshots and a generated Markdown report are stored here. The workflow uploads these as artifacts; download them for historical analysis (90-day retention, subject to repository policy). It does not modify the existing Pages archive.

## Metric contract

- Repository stars, forks and open issues (excluding pull requests via search): public GitHub API counts; not unique users.
- Releases: published non-draft releases in the last 30 days, using pagination.
- Build health: successful / completed default-branch workflow runs created in the last 30 days; excludes the Observatory workflow itself in the portfolio repository. Cancelled runs count as non-success.
- Documentation: presence of README, LICENSE, SECURITY and CONTRIBUTING files; not a quality audit.
- Security and coverage: unavailable until a reviewed public aggregate evidence adapter is configured. Never expose private alerts.
- Package downloads: manual registry observations, separate by package and registry. Counts are not unique installations. No unsupported scraping.
- External adoption: unverified until independent evidence is available.
- Traffic: not collected in v1; requires additional permissions and a rolling-window retention strategy.

Null means unavailable. API failures are recorded by metric and never converted to zero. Public repository allowlist plus visibility check prevents private repository data from entering the report. Manual package observations are historical, not refreshed automatically.

## Next steps

Review the workflow, merge, run manually, then verify daily scheduling. Add reviewed coverage/security aggregate adapters, traffic access, persistent historical storage and a Pages integration only after validating the existing publishing pipeline.

## Phase 2 history

The persist job stores one JSON snapshot per UTC day on the dedicated observatory-data branch, replacing same-day observations. It generates a Markdown trend report on that branch and a reproducible SQLite database as an artifact. Only the persist job has contents write permission; collection remains read-only. The first v1 artifact is not automatically backfilled. Run manually after merge. Branch protection or repository token restrictions may block persistence; inspect the job logs. No package automation or Pages changes are included.

## Phase 3 public assurance evidence

Snapshots now include workflow names, paths and states, detected SPDX license, latest published non-prerelease release and its asset download counts. These are public metadata, not proof of test coverage, vulnerability absence, or registry adoption. Release asset counts are distinct from GHCR and GitHub npm counts. Missing or inaccessible evidence remains null. Historical SQLite remains backward compatible; additional evidence is retained in raw JSON. Registry counts remain manual until a supported source is available.

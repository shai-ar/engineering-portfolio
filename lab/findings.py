"""Synthetic finding policies. See docs/security-cases.md for source and scope."""
import hashlib
import json

LEVELS = {"error": "high", "warning": "medium", "note": "low"}
SEVERITIES = ("review", "low", "medium", "high", "critical")


def _entries(report, strict):
    if not isinstance(report, dict) or (strict and report.get("version") != "2.1.0"):
        raise ValueError("SARIF envelope")
    runs = report.get("runs", None if strict else [])
    if not isinstance(runs, list):
        raise ValueError("invalid runs")
    count = 0
    for run in runs:
        results = run.get("results", None if strict else []) if isinstance(run, dict) else None
        if not isinstance(results, list):
            raise ValueError("invalid results")
        for result in results:
            count += 1
            if strict and count > 10_000:
                raise ValueError("result limit")
            if not isinstance(result, dict):
                raise ValueError("invalid result")
            locations = result.get("locations", None if strict else [])
            if not isinstance(locations, list) or (strict and not locations):
                raise ValueError("invalid locations")
            for loc in locations or [{}]:
                try:
                    physical = loc.get("physicalLocation", {})
                    uri = physical.get("artifactLocation", {}).get("uri", "")
                    line = physical.get("region", {}).get("startLine", 0)
                except AttributeError as exc:
                    raise ValueError("invalid location") from exc
                rule = result.get("ruleId", "" if strict else "unknown")
                if strict and not (isinstance(rule, str) and rule and isinstance(uri, str)
                                   and uri and type(line) is int and line > 0):
                    raise ValueError("invalid location")
                yield run, result, rule, uri, line


def ingest(report):
    """Return unique source coordinates for a strict SARIF 2.1.0 fixture."""
    return sorted({(rule, uri, line) for _, _, rule, uri, line in _entries(report, True)})


def _highest(rows, field):
    retained = {}
    for row in rows:
        key = row["id"]
        if key not in retained or SEVERITIES.index(row[field]) > SEVERITIES.index(retained[key][field]):
            retained[key] = row
    return sorted(retained.values(), key=lambda row: (-SEVERITIES.index(row[field]), row["id"]))


def _scanner_rows(report):
    for run, result, rule, uri, line in _entries(report, False):
        tool = run.get("tool", {}).get("driver", {}).get("name", "unknown")
        key = hashlib.sha256(repr((tool, rule, uri, line)).encode()).hexdigest()
        priority = LEVELS.get(result.get("level", "warning"), "review")
        yield dict(id=key, tool=tool, rule=rule, file=uri, line=line, priority=priority)


def normalize(report):
    """Preserve the workshop's tool-specific fingerprints and partial fixtures."""
    return _highest(_scanner_rows(report), "priority")


def _asset_rows(rows):
    for row in rows:
        key = tuple(row.get(field) for field in ("asset", "rule", "location"))
        if not all(isinstance(value, str) and value for value in key):
            raise ValueError("invalid identity")
        severity = row.get("severity")
        if severity not in SEVERITIES[1:]:
            raise ValueError("invalid severity")
        fingerprint = hashlib.sha256(json.dumps(key).encode()).hexdigest()
        yield dict(id=fingerprint, asset=key[0], rule=key[1], location=key[2],
                   severity=severity, rank=SEVERITIES.index(severity) - 1)


def normalize_assets(rows):
    """Preserve the asset-based identity used by the remediation workflow."""
    return _highest(_asset_rows(rows), "severity")


def transition(state, target, verified=False):
    """Check a requested change. Verification must come from a trusted caller."""
    if (state, target) in {("open", "triaged"), ("triaged", "remediated"), ("closed", "open")}:
        return target
    if state == "remediated" and target == "closed" and verified is True:
        return target
    raise ValueError("invalid transition")

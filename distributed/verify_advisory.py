"""Verify live inference against an already reconciled synthetic report."""
import os


def verify(client, base, headers, expected):
    if (not isinstance(expected, dict)
            or any(type(expected.get(key)) is not int
                   for key in ("orders", "processed", "revenue_minor"))
            or expected["orders"] <= 0 or expected["orders"] != expected["processed"]
            or expected["revenue_minor"] <= 0):
        raise ValueError("expected a nonempty reconciled tenant report")

    response = client.post(base + "/investigate", headers=headers, timeout=90)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict) or payload.get("action_authorized") is not False:
        raise ValueError("advisory must explicitly deny action authority")
    evidence = payload.get("evidence")
    if (evidence != expected
            or any(type(evidence[key]) is not int for key in ("orders", "processed", "revenue_minor"))):
        raise ValueError("model evidence differs from the tenant report")
    text = payload.get("advisory")
    if not isinstance(text, str) or not text.strip() or len(text) > 2000:
        raise ValueError("expected nonempty advisory text within 2000 characters")


def main():
    import httpx

    base = "http://127.0.0.1:8000"
    headers = {"Authorization": "Bearer " + os.environ["TOKEN_A"]}
    with httpx.Client(timeout=5, trust_env=False) as client:
        report = client.get(base + "/report", headers=headers)
        report.raise_for_status()
        verify(client, base, headers, report.json())
    print("Live advisory verified against the reconciled report. Action authority denied.")


if __name__ == "__main__":
    main()

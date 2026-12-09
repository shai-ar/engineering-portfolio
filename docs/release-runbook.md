# Release candidate runbook

Baseline verified in CI run 48288149597: 40 measured submissions, concurrency 8, p95 97.19 ms, 100.42 submissions/s, 41/41 orders processed, revenue 1025 minor units. Not sustained load evidence.

## Release gates
- All regression, distributed integration, secret and security checks pass for the exact release commit.
- Live local inference smoke test passes; output is advisory only.
- Review dependency and image CVEs, licenses, immutable digests and SBOM before deployment.
- Provision TLS ingress, OIDC, separate service roles, broker ACLs, network policies, backups and recovery, metrics and alerting.
- Run sustained load and fault recovery in the target environment.
- Obtain operator approval and record rollback and incident contacts.

## Local deployment and rollback
Follow distributed-enterprise.md with unique ephemeral hexadecimal credentials. Never expose the lab directly to the internet. Back up PostgreSQL and broker state before upgrades. Roll back application image only after checking schema compatibility; do not delete volumes during rollback. Restore backups only after operator authorization and recovery testing.

No production environment is provisioned. The Compose stack is a release candidate for local evaluation, not a production deployment.

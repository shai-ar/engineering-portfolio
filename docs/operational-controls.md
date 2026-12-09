# Operational controls

Role templates separate API and worker table privileges. They are NOLOGIN group roles, not automatically applied to existing deployments. An operator must create distinct login identities, grant membership, set separate connection URLs and rotate the bootstrap password. Verify with the supplied SQL in a disposable database. Tenant isolation still depends on application queries; database row-level security is not implemented.

For broker loss, stop the worker, verify a database backup, inspect outstanding orders, run replay.sql as authorized owner and restart the worker. The idempotent projection prevents duplicate revenue. This is a manual recovery procedure, not an automated disaster recovery guarantee.

Release evidence: the prior five workflows passed for commit 1a029af6d3bb30cec71d27f5144b97c6a200deef, including local model and TLS restore. Remaining gates include OIDC, actual role wiring, broker ACLs, monitoring, image scanning, sustained load and host acceptance.

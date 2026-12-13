# Persistent replica processes

Run `python -m unittest discover -s tests -p 'test_persistent_replica.py' -v` from the repository root. Three independent Python processes expose loopback HTTP endpoints with separate SQLite files. The regression scenario kills one process, writes to surviving endpoints, restarts the killed process using its original database, repairs state, rejects conflicting equal versions and ignores stale versions. Each process exposes JSON counters at `/metrics` (not Prometheus format). CI validation pending.

Single coordinator only: no leader election, atomic quorum commit, authentication, TLS, broker integration or production deployment. Process termination is not a power-loss test. The loopback server is a teaching harness, not a production HTTP server.

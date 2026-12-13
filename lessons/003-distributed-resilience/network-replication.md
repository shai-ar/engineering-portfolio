# Network replication and recovery

Run `python -m unittest discover -s tests -p 'test_network_replica.py' -v` from the repository root.

Three independent HTTP server instances bind ephemeral loopback ports. A single coordinator sends versioned updates, counts acknowledgements, tolerates a disconnected endpoint, and repairs a fresh replica from a surviving replica. The test verifies three initial acknowledgements, two after disconnection, and convergence after repair.

This demonstrates transport failure and state transfer, not CAP guarantees, atomic quorum commits, leader election, durable replicas, or production authentication. Servers share a process and use volatile memory. Next: independent processes, persistent state, explicit partition proxy and broker restart.

Local test passed as part of a ten-test isolated suite. CI pending.

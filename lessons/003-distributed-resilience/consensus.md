# Consensus and leader failover

Run `sh distributed/consensus-recovery.sh` in a disposable Docker environment. Three etcd members run the existing Raft implementation on an isolated Compose network with separate persistent volumes and no published ports. The script discovers the elected leader, stops it, verifies a majority write and linearizable read, stops a second member, verifies minority write failure, restores quorum and verifies recovered state and subsequent writes. The script removes its dedicated Compose project and volumes on exit.

This is an integration experiment with etcd, not an original Raft implementation or a production cluster. TLS, authentication, backup/restore and multi-host deployment are outside scope. CI pending.

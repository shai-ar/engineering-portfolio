# Durable saga coordinator

Run `python -m unittest discover -s tests -p 'test_durable_saga.py' -v`. Two forward steps model an order workflow. A rejected second step triggers compensation of the first. The coordinator persists its cursor in SQLite; participants must deduplicate stable command identities in their own transaction. Tests model a lost response after participant commit, coordinator reopen, replay and compensation, plus successful completion. CI pending.

This is a single-coordinator state machine, not a distributed transaction. Participant commands in the test are recorded in a separate SQLite database; real business side effects, broker transport, multi-coordinator fencing and compensation failure escalation remain outside this experiment.

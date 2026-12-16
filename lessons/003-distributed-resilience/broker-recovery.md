# RabbitMQ recovery probe

Use a disposable local Compose project with the required environment variables described in the repository setup. Run `sh distributed/broker-recovery.sh`. The probe uses a dedicated queue, publisher confirmation, persistent message, manual acknowledgement, broker restart and durable redelivery verification. It purges only the dedicated probe queue. Do not run against a shared or production broker. The broker volume must remain intact between phases.

This is a broker transport test, not an end-to-end business transaction or exactly-once delivery guarantee. Runtime validation is pending.

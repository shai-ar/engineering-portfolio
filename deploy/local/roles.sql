-- Run as database owner; passwords supplied separately by operator.
CREATE ROLE order_api NOLOGIN;
CREATE ROLE order_worker NOLOGIN;
GRANT USAGE ON SCHEMA public TO order_api, order_worker;
GRANT SELECT, INSERT ON orders TO order_api;
GRANT INSERT ON outbox TO order_api;
GRANT SELECT ON processed TO order_api;
GRANT SELECT ON orders, outbox, processed TO order_worker;
GRANT UPDATE(sent) ON outbox TO order_worker;
GRANT INSERT ON processed TO order_worker;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;

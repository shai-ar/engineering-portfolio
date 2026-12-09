-- Operator-only recovery, with worker stopped and verified backup.
-- Requeue unprocessed orders; duplicate delivery is safe for the projection.
BEGIN;
UPDATE outbox o SET sent=false
WHERE sent AND NOT EXISTS
(SELECT 1 FROM processed p WHERE p.tenant=o.tenant AND p.id=o.id);
COMMIT;

BEGIN;
\i /tmp/roles.sql
SET ROLE order_api;
SELECT count(*) FROM orders;
DO $$ BEGIN
  BEGIN
    DELETE FROM orders;
    RAISE EXCEPTION 'unexpected delete privilege';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
END $$;
RESET ROLE;
SET ROLE order_worker;
SELECT count(*) FROM outbox;
DO $$ BEGIN
  BEGIN
    INSERT INTO orders VALUES ('test','denied',1);
    RAISE EXCEPTION 'unexpected insert privilege';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
END $$;
RESET ROLE;
ROLLBACK;

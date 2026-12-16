# Storage constraints and access paths

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 077 Conditional uniqueness

Permit historical aliases while enforcing one active alias. Observe the rejected duplicate without losing the archived row.

    >>> import sqlite3
    >>> db = sqlite3.connect(':memory:')
    >>> _ = db.executescript("CREATE TABLE names(k,active); CREATE UNIQUE INDEX current ON names(k) WHERE active=1; INSERT OR IGNORE INTO names VALUES('a',0),('a',1),('a',1);")
    >>> rows = db.execute("SELECT active FROM names ORDER BY active").fetchall()
    >>> db.close()
    >>> rows
    [(0,), (1,)]

An index on active rows keeps history cheap to store. Ignoring duplicates hides diagnostics, so verify that a second active alias did not survive.

    >>> rows.count((1,))>1
    False


## 078 Referential cleanup

Enable foreign keys on the current connection and remove a parent. Compare child counts with enforcement disabled.

    >>> import sqlite3
    >>> db = sqlite3.connect(':memory:')
    >>> _ = db.executescript("PRAGMA foreign_keys=ON; CREATE TABLE p(id PRIMARY KEY); CREATE TABLE c(pid REFERENCES p ON DELETE CASCADE); INSERT INTO p VALUES(1); INSERT INTO c VALUES(1); DELETE FROM p;")
    >>> count = db.execute("SELECT count(*) FROM c").fetchone()
    >>> db.close()
    >>> count
    (0,)

Database-side cascades prevent orphan rows but can amplify writes. A nonzero child count after deletion would violate the relationship.

    >>> count[0]>0
    False


## 079 Keyset pagination

Continue after a compound cursor. A timestamp alone would skip the second item with the same time.

    >>> import sqlite3
    >>> db = sqlite3.connect(':memory:')
    >>> rows = db.execute("WITH log(t,id) AS (VALUES(3,1),(3,2),(4,1),(5,1)) SELECT * FROM log WHERE (t,id)>(?,?) ORDER BY t,id LIMIT 2",(3,1)).fetchall()
    >>> db.close()
    >>> rows
    [(3, 2), (4, 1)]

A compound cursor handles equal timestamps with an index. The earlier boundary row must never recur. Concurrent changes to sort keys still require snapshots.

    >>> (3,1) in rows
    False


## 080 Monotone projections

Ignore stale updates by comparing incoming and stored versions in the upsert. Reverse input order to check convergence.

    >>> import sqlite3
    >>> db = sqlite3.connect(':memory:')
    >>> _ = db.execute("CREATE TABLE projection(k PRIMARY KEY,v)")
    >>> _ = db.executemany("INSERT INTO projection VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v WHERE excluded.v>projection.v", [('x',3),('x',1)])
    >>> row = db.execute("SELECT v FROM projection").fetchone()
    >>> db.close()
    >>> row
    (3,)

## 081 Point-in-time copies

Copy a committed database and change the source. Verify the destination remains independent.

    >>> import sqlite3
    >>> source, dest = sqlite3.connect(':memory:'), sqlite3.connect(':memory:')
    >>> _ = source.executescript("CREATE TABLE x(v); INSERT INTO x VALUES(7);")
    >>> source.backup(dest)
    >>> _ = source.execute("UPDATE x SET v=8")
    >>> values = [db.execute("SELECT v FROM x").fetchone()[0] for db in (source,dest)]
    >>> source.close()
    >>> dest.close()
    >>> values
    [8, 7]

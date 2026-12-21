"""Bronze arrivals, versioned Silver transactions and Gold positions in SQLite."""
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE bronze(fund TEXT, txn TEXT, version INTEGER, currency TEXT, cents INTEGER);
CREATE TABLE silver(fund TEXT, txn TEXT, version INTEGER, currency TEXT, cents INTEGER,
                    PRIMARY KEY(fund, txn));
CREATE VIEW gold AS SELECT fund, currency, SUM(cents) AS net_cents
                    FROM silver GROUP BY fund, currency;
""")


def load(rows):
    # Preserve the raw batch even when the curated refresh is blocked.
    with db:
        db.executemany("INSERT INTO bronze VALUES (?,?,?,?,?)", rows)
    conflict = db.execute("""
        SELECT fund, txn, version FROM bronze GROUP BY fund, txn, version
        HAVING COUNT(DISTINCT currency)>1 OR COUNT(DISTINCT cents)>1
    """).fetchone()
    if conflict:
        raise ValueError("Conflicting source version: " + str(conflict))
    with db:
        db.executemany("""
            INSERT INTO silver VALUES (?,?,?,?,?)
            ON CONFLICT(fund,txn) DO UPDATE SET
              version=excluded.version, currency=excluded.currency, cents=excluded.cents
            WHERE excluded.version > silver.version
        """, rows)
    return db.execute("SELECT * FROM gold ORDER BY fund,currency").fetchall()


if __name__ == "__main__":
    batch = [("A","T1",1,"INR",120000), ("A","T2",1,"INR",-20000),
             ("A","T1",2,"INR",110000), ("A","T3",1,"USD",500)]
    expected = [("A","INR",90000), ("A","USD",500)]
    assert load(batch) == expected
    replay = load(list(reversed(batch)))
    assert replay == expected
    try:
        load([("A","T1",2,"INR",90000)])
    except ValueError as error:
        print(error)
    else:
        raise AssertionError("Conflict was missed")
    print("Last verified positions in minor units:", replay)


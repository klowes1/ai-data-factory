import duckdb

from factory.config import DB_PATH


con = duckdb.connect(str(DB_PATH), read_only=True)
cols = con.execute(
    "SELECT column_name, data_type FROM information_schema.columns "
    "WHERE table_name = 'sales' ORDER BY ordinal_position"
).fetchall()

for col, dtype in cols:
    n_distinct, n_null = con.execute(
        f'SELECT COUNT(DISTINCT "{col}"), COUNT(*) - COUNT("{col}") FROM sales'
    ).fetchone()
    print(f"\n{col} ({dtype}): {n_distinct:,} distinct, {n_null:,} null")
    if dtype in ("VARCHAR",) and n_distinct <= 50:
        top = con.execute(
            f'SELECT "{col}", COUNT(*) c FROM sales GROUP BY 1 ORDER BY c DESC LIMIT 5'
        ).fetchall()
        print("  top:", [t[0] for t in top])
    else:
        lo, hi = con.execute(f'SELECT MIN("{col}"), MAX("{col}") FROM sales').fetchone()
        print(f"  range: {lo} to {hi}")
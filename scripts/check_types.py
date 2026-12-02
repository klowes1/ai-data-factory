import duckdb

from factory.config import DB_PATH

con = duckdb.connect(str(DB_PATH), read_only=True)

print("Column types:")
for name, dtype, *_ in con.execute("DESCRIBE sales").fetchall():
    print(f"  {name}: {dtype}")

print("\nSample values:")
print(con.execute(
    "SELECT state_bottle_cost, state_bottle_retail, sales_dollars FROM sales LIMIT 5"
).fetchall())

for col in ("state_bottle_cost", "state_bottle_retail", "sales_dollars"):
    print(f"\nNon-numeric values in {col}:")
    print(con.execute(
        f"SELECT {col}, COUNT(*) FROM sales "
        f"WHERE {col} IS NOT NULL AND TRY_CAST({col} AS DOUBLE) IS NULL "
        f"GROUP BY 1 ORDER BY 2 DESC LIMIT 5"
    ).fetchall())
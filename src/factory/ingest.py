import sys
import duckdb

pattern = sys.argv[1] if len(sys.argv) > 1 else "data/*liquor_*.csv"
con = duckdb.connect("data/liquor.duckdb")

# Entirely NULL in the 2024 source data, so they are left out (see DECISIONS.md)
EMPTY_COLUMNS = ["state_bottle_cost", "state_bottle_retail"]

con.execute(
    f"""
    CREATE OR REPLACE TABLE sales AS
    SELECT * EXCLUDE ({", ".join(EMPTY_COLUMNS)}) 
    FROM read_csv(
        '{pattern}',
        normalize_names=true,
        union_by_name=true,
        filename=true
    )
    """
)

print("Rows per file: ")
for fname, n in con.execute(
    "SELECT filename, COUNT(*) FROM sales GROUP BY filename ORDER BY filename"
).fetchall():
    print(f"{fname}: {n:,}")

con.execute("ALTER TABLE sales DROP COLUMN filename")

print("\nSchema: ")
for name, dtype, *_ in con.execute("DESCRIBE sales").fetchall():
    print(f"{name}: {dtype}")
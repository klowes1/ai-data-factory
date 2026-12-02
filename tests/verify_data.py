import duckdb

from factory.config import DB_PATH

con = duckdb.connect(str(DB_PATH), read_only=True)

def show(label, sql):
    print(f"\n{label}")
    print(con.execute(sql).fetchall())

show("Date range", "SELECT MIN(ordered_on), MAX(ordered_on) FROM sales")
show("Rows vs distinct invoice_id", "SELECT COUNT(*), COUNT(DISTINCT invoice_id) FROM sales")
show(
    "Liter mismatches (bottles x volume)",
    "SELECT COUNT(*) FROM sales "
    "WHERE ABS(sales_liters - sales_bottles * bottle_volume_ml / 1000.0) > 0.01",
)
show("Negative quantities or dollars", "SELECT COUNT(*) FROM sales WHERE sales_bottles < 0 OR sales_dollars < 0")
show("Counties with more than one FIPS code", "SELECT county_name, COUNT(DISTINCT county_fips_code) FROM sales GROUP BY 1 HAVING COUNT(DISTINCT county_fips_code) > 1")
show("Sample county_name values", "SELECT DISTINCT county_name FROM sales LIMIT 5")
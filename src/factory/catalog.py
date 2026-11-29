import duckdb

from factory.config import DB_PATH

def load_catalog(db_path = DB_PATH) -> dict[str, dict[str, str]]:
    """Return {table: {column: data_type}} read straight from the database."""
    con = duckdb.connect(str(db_path), read_only = True)
    try:
        rows = con.execute(
            "SELECT table_name, column_name, data_type "
            "FROM information_schema.columns "
            "WHERE table_schema = 'main' "
            "ORDER BY table_name, ordinal_position"
        ).fetchall()
    finally:
        con.close()

    catalog: dict[str, dict[str, str]] = {}
    for table, column, dtype in rows:
        catalog.setdefault(table, {})[column] = dtype
    return catalog
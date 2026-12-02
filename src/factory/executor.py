import duckdb

from factory.config import DB_PATH


def run_query(sql: str, limit: int = 1000) -> dict:
    """Run a query read-only with a row cap. Returns an error instead of raising on bad SQL."""
    con = duckdb.connect(str(DB_PATH), read_only=True)
    try:
        wrapped = f"SELECT * FROM ({sql.rstrip().rstrip(';')}) LIMIT {int(limit)}"
        result = con.execute(wrapped)
        columns = [d[0] for d in result.description]
        return {"columns": columns, "rows": result.fetchall(), "error": None}
    except duckdb.Error as e:
        return {"columns": [], "rows": [], "error": str(e)}
    finally:
        con.close()
import pytest

from factory.catalog import load_catalog
from factory.config import DB_PATH
from factory.executor import run_query

pytestmark = pytest.mark.skipif(not DB_PATH.exists(), reason="database not built")


def test_valid_query_returns_rows():
    result = run_query(
        "SELECT county_name, SUM(sales_dollars) AS total "
        "FROM sales GROUP BY county_name ORDER BY total DESC",
        limit=5,
    )
    assert result["error"] is None
    assert result["columns"] == ["county_name", "total"]
    assert len(result["rows"]) == 5


def test_limit_is_enforced():
    result = run_query("SELECT * FROM sales", limit=10)
    assert len(result["rows"]) == 10


def test_bad_sql_returns_error_not_exception():
    result = run_query("SELECT nope FROM sales")
    assert result["error"] is not None
    assert result["rows"] == []


def test_drop_is_rejected_and_table_survives():
    result = run_query("DROP TABLE sales")
    assert result["error"] is not None
    assert "sales" in load_catalog()
from factory.validator import validate_sql

CATALOG = {
    "sales": {
        "invoice_id": "VARCHAR",
        "ordered_on": "DATE",
        "store_name": "VARCHAR",
        "county_name": "VARCHAR",
        "category_name": "VARCHAR",
        "vendor_name": "VARCHAR",
        "sales_bottles": "BIGINT",
        "sales_dollars": "DOUBLE",
        "sales_liters": "DOUBLE",
    }
}


def test_valid_select():
    sql = "SELECT county_name, SUM(sales_dollars) FROM sales GROUP BY county_name"
    assert validate_sql(sql, CATALOG) == []


def test_unknown_table():
    errors = validate_sql("SELECT county_name FROM customers", CATALOG)
    assert any("Unknown table" in e for e in errors)


def test_unknown_column():
    errors = validate_sql("SELECT profit FROM sales", CATALOG)
    assert any("Unknown column: profit" in e for e in errors)


def test_non_select_rejected():
    errors = validate_sql("DROP TABLE sales", CATALOG)
    assert any("SELECT" in e for e in errors)


def test_syntax_error():
    assert validate_sql("SELEC county_name FRM sales", CATALOG)


def test_select_alias_in_order_by():
    sql = "SELECT SUM(sales_dollars) AS total FROM sales ORDER BY total"
    assert validate_sql(sql, CATALOG) == []


def test_cte():
    sql = (
        "WITH t AS (SELECT county_name, SUM(sales_dollars) AS d "
        "FROM sales GROUP BY 1) SELECT * FROM t ORDER BY d"
    )
    assert validate_sql(sql, CATALOG) == []


def test_table_alias():
    assert validate_sql("SELECT s.county_name FROM sales s", CATALOG) == []


def test_qualified_unknown_column():
    assert validate_sql("SELECT s.profit FROM sales s", CATALOG)


def test_table_function_blocked():
    assert validate_sql("SELECT * FROM read_csv('/etc/passwd')", CATALOG)
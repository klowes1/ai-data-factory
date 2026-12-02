import sqlglot
from sqlglot import exp


def validate_sql(sql: str, catalog: dict[str, dict[str, str]]) -> list[str]:
    """Return a list of problems; an empty list means the SQL passed."""
    try:
        tree = sqlglot.parse_one(sql, read="duckdb")
    except sqlglot.errors.ParseError as e:
        return [f"SQL does not parse: {e}"]

    errors: list[str] = []
    if not isinstance(tree, (exp.Select, exp.Union)):
        return ["Only SELECT statements are allowed."]

    cte_names = {c.alias for c in tree.find_all(exp.CTE)}
    select_aliases = {a.alias for a in tree.find_all(exp.Alias)}

    real_tables: dict[str, str] = {}  # alias or name -> real table name
    for t in tree.find_all(exp.Table):
        if not isinstance(t.this, exp.Identifier):
            errors.append("Table functions (like read_csv) are not allowed.")
            continue
        if t.name in cte_names:
            continue
        if t.name not in catalog:
            errors.append(f"Unknown table: {t.name}")
        else:
            real_tables[t.alias or t.name] = t.name

    known = set(select_aliases)
    for table in real_tables.values():
        known |= set(catalog[table])

    for c in tree.find_all(exp.Column):
        if isinstance(c.this, exp.Star):
            continue
        if c.table and c.table in real_tables:
            if c.name not in catalog[real_tables[c.table]]:
                errors.append(f"Unknown column: {c.table}.{c.name}")
        elif c.table:
            continue  # qualifier is a CTE or subquery alias; skip
        elif c.name not in known:
            errors.append(f"Unknown column: {c.name}")
    return errors
import sqlite3
from olap import H, LEVELS, ask, query, show, check

db = sqlite3.connect("warehouse.db")
def get_filter():
    f = ask(f"Filter level ({'/'.join(LEVELS)}): ", LEVELS)
    return f, [v.strip() for v in ask(f"Value(s) for {f}: ").split(",")]
groups = [ask("Show sales by level: ", LEVELS)]
filters = dict([get_filter(), get_filter()])   # TWO filters (use different dimensions)
rows = query(db, groups, filters)
show(groups, rows, False)
print("Cross-check:", "MATCH" if check(groups, filters, rows) else "MISMATCH")

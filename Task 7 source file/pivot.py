import sqlite3
from olap import H, LEVELS, ask, query, show, check

db = sqlite3.connect("warehouse.db")
groups = [ask("Row level: ", LEVELS), ask("Column level: ", LEVELS)]
filters = {}
rows = query(db, groups, filters)
show(groups, rows, True)
print("Cross-check:", "MATCH" if check(groups, filters, rows) else "MISMATCH")

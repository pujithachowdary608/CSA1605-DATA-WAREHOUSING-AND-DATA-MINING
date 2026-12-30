import sqlite3
from olap import H, LEVELS, ask, query, show, check

db = sqlite3.connect("warehouse.db")
dim = ask("Dimension (date/product/store): ", list(H))
level = ask(f"Roll up from ({'/'.join(H[dim][1:])}): ", H[dim][1:])
groups = [H[dim][H[dim].index(level)-1]]   # one level UP
filters = {}
rows = query(db, groups, filters)
show(groups, rows, False)
print("Cross-check:", "MATCH" if check(groups, filters, rows) else "MISMATCH")

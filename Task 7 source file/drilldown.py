import sqlite3
from olap import H, LEVELS, ask, query, show, check

db = sqlite3.connect("warehouse.db")
dim = ask("Dimension (date/product/store): ", list(H))
level = ask(f"Drill down from ({'/'.join(H[dim][:-1])}): ", H[dim][:-1])
value = ask(f"Which {level}: ")
i = H[dim].index(level)
groups = [H[dim][i+1]]                     # one level DOWN
filters = {level: [value]}
rows = query(db, groups, filters)
show(groups, rows, False)
print("Cross-check:", "MATCH" if check(groups, filters, rows) else "MISMATCH")

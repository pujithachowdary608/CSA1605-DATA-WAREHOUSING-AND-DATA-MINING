"""Interactive OLAP on the retail warehouse. Run generate_data.py first."""
import sqlite3, sys
from reconcile import check

H = {"date":["year","quarter","month"], "product":["category","product"], "store":["region","city"]}
LEVELS = [l for v in H.values() for l in v]

def ask(prompt, valid=None):
    while True:
        v = input(prompt).strip()
        if not sys.stdin.isatty(): print(v)
        if valid is None or v in valid: return v
        print("  choose from:", ", ".join(valid))

def query(db, groups, filters):
    """groups: level names; filters: {level:[values]}. Returns [(*groups, sales)]."""
    assert all(c in LEVELS for c in [*groups,*filters])
    where = " AND ".join(f"{c} IN ({','.join('?'*len(v))})" for c,v in filters.items()) or "1"
    g = ",".join(groups)
    sql = (f"SELECT {g+',' if g else ''} COALESCE(SUM(amount),0) FROM fact_sales "
           "JOIN dim_date USING(date_id) JOIN dim_product USING(product_id) "
           f"JOIN dim_store USING(store_id) WHERE {where}" + (f" GROUP BY {g} ORDER BY {g}" if g else ""))
    return db.execute(sql, [x for v in filters.values() for x in v]).fetchall()

def show(groups, rows, pivot):
    total = sum(r[-1] for r in rows)
    if pivot:
        cols = sorted({r[1] for r in rows}); cells = {(r[0],r[1]):r[2] for r in rows}
        print(f"{groups[0]:<14}" + "".join(f"{c:>15}" for c in cols) + f"{'TOTAL':>16}")
        for k in sorted({r[0] for r in rows}):
            v = [cells.get((k,c),0) for c in cols]
            print(f"{k!s:<14}" + "".join(f"{x:>15,}" for x in v) + f"{sum(v):>16,}")
    else:
        print("".join(f"{g:<14}" for g in groups) + f"{'sales (Rs)':>16}")
        for r in rows: print("".join(f"{x!s:<14}" for x in r[:-1]) + f"{r[-1]:>16,}")
    print(f"GRAND TOTAL: {total:,}")

def main():
    db = sqlite3.connect("warehouse.db")
    while True:
        op = ask("\nOperation (rollup/drilldown/slice/dice/pivot/quit): ",
                 ["rollup","drilldown","slice","dice","pivot","quit"])
        if op == "quit": break
        dim = ask("Dimension (date/product/store): ", list(H))
        level = ask(f"Level ({'/'.join(H[dim])}): ", H[dim])
        groups, filters, i = [level], {}, H[dim].index(level)
        if op == "rollup":
            groups = H[dim][:i][-1:]
            print(f"Rolling up {level} -> {groups[0] if groups else 'ALL'}")
        if op == "drilldown":
            if i+1 == len(H[dim]): print("Already at the lowest level."); continue
            groups = H[dim][i:i+2]
        if op == "pivot":
            d2 = ask("Column dimension: ", [d for d in H if d != dim])
            groups.append(ask(f"Column level ({'/'.join(H[d2])}): ", H[d2]))
        n = 1 if op == "slice" else 2 if op == "dice" else int(ask("Number of filters (0-3): ", list("0123")))
        for _ in range(n):
            f = ask(f"Filter level ({'/'.join(LEVELS)}): ", LEVELS)
            vals = ask(f"Value(s) for {f}, comma separated: ").split(",")
            filters[f] = [v.strip() for v in vals]
        rows = query(db, groups, filters)
        if not rows or (not groups and rows[0][0] == 0): print("No matching data."); continue
        show(groups, rows, op == "pivot")
        print("Cross-check against source CSV:", "MATCH" if check(groups, filters, rows) else "MISMATCH")

if __name__ == "__main__": main()

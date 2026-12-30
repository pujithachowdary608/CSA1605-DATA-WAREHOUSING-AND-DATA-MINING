"""Independent check: re-aggregates the source CSVs in plain Python (no SQL)."""
import csv, sqlite3, time
from collections import defaultdict

def read(name):
    with open(name+".csv") as f: yield from csv.DictReader(f)

def check(groups, filters, rows):
    dims = [(k, {r[k]:r for r in read(t)}) for k,t in
            [("date_id","dim_date"),("product_id","dim_product"),("store_id","dim_store")]]
    out = defaultdict(int)
    for f in read("fact_sales"):
        rec = {}
        for k,d in dims: rec.update(d[f[k]])
        if all(rec[c] in v for c,v in filters.items()):
            out[tuple(rec[g] for g in groups)] += int(f["amount"])
    return dict(out) == {tuple(str(x) for x in r[:-1]):r[-1] for r in rows}

if __name__ == "__main__":
    from generate_data import build
    from olap import query
    print(f"{'rows':>10}{'source total':>18}{'warehouse total':>18}{'status':>8}{'query s':>9}")
    for n in [1000,10000,100000,1000000]:
        build(n)
        src = sum(int(r["amount"]) for r in read("fact_sales"))
        db = sqlite3.connect("warehouse.db")
        t = time.time(); rows = query(db, ["region","category"], {}); t = time.time()-t
        wh = query(db, [], {})[0][0]
        ok = src == wh and check(["region","category"], {}, rows)
        print(f"{n:>10,}{src:>18,}{wh:>18,}{'MATCH' if ok else 'FAIL':>8}{t:>9.3f}")
        db.close()

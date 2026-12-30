"""Connection, timing and plan measurement shared by all scripts."""
import os, statistics, psycopg2
DSN = os.getenv("PG_DSN", "host=localhost dbname=task8 user=postgres password=postgres")
SCHEMAS = {"oltp":"(i) OLTP", "star":"(ii) Star", "opt":"(iii) Star+Index/Summary"}

def connect():
    c = psycopg2.connect(DSN); c.autocommit = True
    cur = c.cursor(); cur.execute("SET max_parallel_workers_per_gather=0; SET jit=off")
    return cur

def walk(node, depth=0):
    yield node, depth
    for child in node.get("Plans", []): yield from walk(child, depth+1)

def measure(cur, schema, sql, runs=5):
    cur.execute(f"SET search_path={schema}")
    cur.execute(sql); result = cur.fetchall()          # warm-up and result
    plans = []
    for _ in range(runs):
        cur.execute("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + sql)
        plans.append(cur.fetchone()[0][0])
    top = plans[-1]["Plan"]; rows = joins = 0; text = []
    for n, d in walk(top):
        kind = n["Node Type"]; rel = n.get("Relation Name"); idx = n.get("Index Name")
        if rel:  # rows read = returned + discarded by filters, over all loops
            rows += (n["Actual Rows"] + n.get("Rows Removed by Filter",0)
                     + n.get("Rows Removed by Index Recheck",0)) * n["Actual Loops"]
        joins += kind in ("Hash Join","Nested Loop","Merge Join")
        text.append("  "*d + kind + (f" on {rel}" if rel else "") + (f" [{idx}]" if idx else "")
                    + f" (rows={n['Actual Rows']:,} loops={n['Actual Loops']:,})")
    return dict(ms=statistics.median(p["Execution Time"] for p in plans), rows=int(rows),
                joins=joins, buffers=top["Shared Hit Blocks"]+top["Shared Read Blocks"],
                plan="\n".join(text), result=result)

def run_query(cur, name, queries):
    out = {s: measure(cur, s, q) for s, q in queries.items()}
    print(f"{name}\n{'design':<26}{'time ms':>10}{'rows read':>12}{'joins':>7}{'buffers':>9}")
    for s, m in out.items():
        print(f"{SCHEMAS[s]:<26}{m['ms']:>10.2f}{m['rows']:>12,}{m['joins']:>7}{m['buffers']:>9,}")
    same = out["oltp"]["result"] == out["star"]["result"] == out["opt"]["result"]
    print("Results identical across designs:", "YES" if same else "NO")
    assert same
    return out

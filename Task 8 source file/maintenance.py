"""Trade-off: cost of loading 10,000 new facts, and summary staleness/refresh."""
import time
from common import connect
from structures import EXTRA
cur = connect()
def timed(sql):
    t = time.time(); cur.execute(sql); return time.time()-t
for schema in ["star","opt"]:
    cur.execute(f"SET search_path={schema}; BEGIN")
    secs = timed("INSERT INTO fact_sales SELECT line_id+100000000,date_id,product_id,store_id,quantity,amount "
                 "FROM fact_sales ORDER BY line_id LIMIT 10000")
    print(f"Insert 10,000 rows into {schema:<5}: {secs:.3f} s")
    if schema == "opt":
        cur.execute("SELECT (SELECT sum(amount) FROM fact_sales) - (SELECT sum(amount) FROM agg_sales)")
        print(f"Summary is stale by Rs {int(cur.fetchone()[0]):,}")
        secs = timed("DROP TABLE agg_sales; " + EXTRA["agg_sales"])
        print(f"Full summary refresh: {secs:.3f} s")
    cur.execute("ROLLBACK")

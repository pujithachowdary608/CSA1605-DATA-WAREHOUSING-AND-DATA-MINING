"""(iii): copy of the star schema plus indexes and a summary table; measures cost."""
import time
from common import connect

COPY = "DROP SCHEMA IF EXISTS opt CASCADE; CREATE SCHEMA opt; SET search_path=opt;" + "".join(
    f"CREATE TABLE {t} (LIKE star.{t} INCLUDING ALL); INSERT INTO {t} SELECT * FROM star.{t};"
    for t in ["dim_date","dim_product","dim_store","fact_sales"])
EXTRA = {
 "ix_fact_store_date": "CREATE INDEX ix_fact_store_date ON fact_sales(store_id,date_id) INCLUDE (product_id,amount)",
 "ix_fact_product_date": "CREATE INDEX ix_fact_product_date ON fact_sales(product_id,date_id) INCLUDE (amount)",
 "agg_sales": """CREATE TABLE agg_sales AS SELECT year, month, region, city, category,
   sum(quantity) quantity, sum(amount) amount FROM fact_sales JOIN dim_date USING(date_id)
   JOIN dim_product USING(product_id) JOIN dim_store USING(store_id) GROUP BY 1,2,3,4,5"""}

def build():
    cur = connect(); cur.execute(COPY); out = {}
    for name, sql in EXTRA.items():
        t = time.time(); cur.execute(sql); secs = time.time()-t
        cur.execute(f"SELECT pg_total_relation_size('opt.{name}')")
        out[name] = (secs, cur.fetchone()[0])
    cur.execute("VACUUM ANALYZE opt.fact_sales"); cur.execute("ANALYZE opt.agg_sales")
    cur.execute("SELECT pg_total_relation_size('star.fact_sales'), (SELECT count(*) FROM agg_sales)")
    fact, agg = cur.fetchone()
    print(f"{'structure':<24}{'build s':>9}{'size MB':>10}")
    for k,(s,b) in out.items(): print(f"{k:<24}{s:>9.3f}{b/1e6:>10.2f}")
    print(f"Base fact table: {fact/1e6:.2f} MB; summary rows: {agg:,}")
    return out, fact, agg

if __name__ == "__main__": build()

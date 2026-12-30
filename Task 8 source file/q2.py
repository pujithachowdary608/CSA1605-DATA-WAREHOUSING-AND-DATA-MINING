from common import connect, run_query

TITLE = "Q2: Monthly Electronics sales in 2025"
QUERIES = {
"oltp": """SELECT extract(month from o.order_date)::int, sum(l.quantity*l.unit_price)
FROM order_line l JOIN sales_order o USING(order_id) JOIN product p USING(product_id)
 JOIN category c USING(category_id) JOIN store st USING(store_id) JOIN city ci USING(city_id) JOIN region r USING(region_id)
WHERE c.category='Electronics' AND o.order_date>='2025-01-01' AND o.order_date<'2026-01-01'
GROUP BY 1 ORDER BY 1""",
"star": """SELECT d.month, sum(f.amount)
FROM fact_sales f JOIN dim_date d USING(date_id) JOIN dim_product p USING(product_id) JOIN dim_store s USING(store_id)
WHERE p.category='Electronics' AND d.year=2025 GROUP BY 1 ORDER BY 1""",
"opt": """SELECT month, sum(amount)::bigint FROM agg_sales
WHERE category='Electronics' AND year=2025 GROUP BY 1 ORDER BY 1"""}

if __name__ == "__main__":
    out = run_query(connect(), TITLE, QUERIES)
    for design, m in out.items():
        print(f"\n--- plan: {design} ---\n{m['plan']}")

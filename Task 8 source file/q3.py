from common import connect, run_query

TITLE = "Q3: Product sales in Chennai, Q4 2025"
QUERIES = {
"oltp": """SELECT p.product, sum(l.quantity*l.unit_price)
FROM order_line l JOIN sales_order o USING(order_id) JOIN product p USING(product_id)
 JOIN category c USING(category_id) JOIN store st USING(store_id) JOIN city ci USING(city_id) JOIN region r USING(region_id)
WHERE ci.city='Chennai' AND o.order_date>='2025-10-01' AND o.order_date<'2026-01-01'
GROUP BY 1 ORDER BY 1""",
"star": """SELECT p.product, sum(f.amount)
FROM fact_sales f JOIN dim_date d USING(date_id) JOIN dim_product p USING(product_id) JOIN dim_store s USING(store_id)
WHERE s.city='Chennai' AND d.year=2025 AND d.quarter=4 GROUP BY 1 ORDER BY 1""",
"opt": """SELECT p.product, sum(f.amount)
FROM fact_sales f JOIN dim_date d USING(date_id) JOIN dim_product p USING(product_id) JOIN dim_store s USING(store_id)
WHERE s.city='Chennai' AND d.year=2025 AND d.quarter=4 GROUP BY 1 ORDER BY 1"""}

if __name__ == "__main__":
    out = run_query(connect(), TITLE, QUERIES)
    for design, m in out.items():
        print(f"\n--- plan: {design} ---\n{m['plan']}")

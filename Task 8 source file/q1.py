from common import connect, run_query

TITLE = "Q1: Sales by region and category"
QUERIES = {
"oltp": """SELECT r.region, c.category, sum(l.quantity*l.unit_price)
FROM order_line l JOIN sales_order o USING(order_id) JOIN product p USING(product_id)
 JOIN category c USING(category_id) JOIN store st USING(store_id) JOIN city ci USING(city_id) JOIN region r USING(region_id)
GROUP BY 1,2 ORDER BY 1,2""",
"star": """SELECT s.region, p.category, sum(f.amount)
FROM fact_sales f JOIN dim_date d USING(date_id) JOIN dim_product p USING(product_id) JOIN dim_store s USING(store_id)
GROUP BY 1,2 ORDER BY 1,2""",
"opt": """SELECT region, category, sum(amount)::bigint FROM agg_sales
GROUP BY 1,2 ORDER BY 1,2"""}

if __name__ == "__main__":
    out = run_query(connect(), TITLE, QUERIES)
    for design, m in out.items():
        print(f"\n--- plan: {design} ---\n{m['plan']}")

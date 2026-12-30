"""Builds OLTP and star schemas. Usage: python setup_data.py [order_lines]
Synthetic data (seed 0.42): random date in 2024-2025, store, product, quantity 1-5;
about 3 lines per order. The star schema is loaded from the OLTP tables (ETL)."""
import sys, time
from common import connect

OLTP = """
DROP SCHEMA IF EXISTS oltp, star, opt CASCADE; CREATE SCHEMA oltp; SET search_path=oltp;
CREATE TABLE region(region_id int PRIMARY KEY, region text);
CREATE TABLE city(city_id int PRIMARY KEY, city text, region_id int REFERENCES region);
CREATE TABLE store(store_id int PRIMARY KEY, city_id int REFERENCES city);
CREATE TABLE category(category_id int PRIMARY KEY, category text);
CREATE TABLE product(product_id int PRIMARY KEY, product text, category_id int REFERENCES category, price int);
CREATE TABLE sales_order(order_id int PRIMARY KEY, order_date date, store_id int REFERENCES store);
CREATE TABLE order_line(line_id int PRIMARY KEY, order_id int REFERENCES sales_order,
  product_id int REFERENCES product, quantity int, unit_price int);
INSERT INTO region VALUES (1,'South'),(2,'North'),(3,'West');
INSERT INTO city VALUES (1,'Chennai',1),(2,'Bengaluru',1),(3,'Delhi',2),(4,'Jaipur',2),(5,'Mumbai',3),(6,'Pune',3);
INSERT INTO store SELECT city_id, city_id FROM city;
INSERT INTO category VALUES (1,'Electronics'),(2,'Grocery'),(3,'Clothing');
INSERT INTO product VALUES (1,'Phone',1,15000),(2,'Laptop',1,55000),(3,'Headset',1,2000),(4,'Rice',2,60),
 (5,'Oil',2,150),(6,'Tea',2,250),(7,'Shirt',3,800),(8,'Saree',3,2500),(9,'Jeans',3,1500);
"""
DATA = """
SELECT setseed(0.42);
INSERT INTO sales_order SELECT i, date '2024-01-01' + floor(random()*731)::int,
  1+floor(random()*6)::int FROM generate_series(1,({n}+2)/3) i;
INSERT INTO order_line SELECT g.i, (g.i+2)/3, p.product_id, 1+floor(random()*5)::int, p.price
  FROM (SELECT i, 1+floor(random()*9)::int pid FROM generate_series(1,{n}) i) g
  JOIN product p ON p.product_id=g.pid;
ANALYZE;
"""
STAR = """
CREATE SCHEMA star; SET search_path=star;
CREATE TABLE dim_date AS SELECT to_char(d,'YYYYMMDD')::int date_id, d::date full_date,
  extract(year from d)::int AS year, extract(quarter from d)::int AS quarter, extract(month from d)::int AS month
  FROM generate_series(date '2024-01-01', date '2025-12-31', interval '1 day') d;
CREATE TABLE dim_product AS SELECT product_id, product, category FROM oltp.product JOIN oltp.category USING(category_id);
CREATE TABLE dim_store AS SELECT store_id, city, region FROM oltp.store JOIN oltp.city USING(city_id) JOIN oltp.region USING(region_id);
CREATE TABLE fact_sales AS SELECT line_id, to_char(order_date,'YYYYMMDD')::int date_id, product_id, store_id,
  quantity, quantity*unit_price AS amount FROM oltp.order_line JOIN oltp.sales_order USING(order_id);
ALTER TABLE dim_date ADD PRIMARY KEY(date_id); ALTER TABLE dim_product ADD PRIMARY KEY(product_id);
ALTER TABLE dim_store ADD PRIMARY KEY(store_id); ALTER TABLE fact_sales ADD PRIMARY KEY(line_id);
ANALYZE;
"""
def build(n):
    cur = connect()
    t = time.time(); cur.execute(OLTP + DATA.format(n=int(n))); a = time.time()-t
    t = time.time(); cur.execute(STAR); b = time.time()-t
    print(f"{n:,} order lines | OLTP load {a:.2f} s | star ETL load {b:.2f} s")
    return a, b

if __name__ == "__main__":
    build(int(sys.argv[1]) if len(sys.argv)>1 else 1000000)

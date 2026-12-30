"""Synthetic retail star schema. Usage: python generate_data.py [fact_rows]
Method: fixed seed (42); random date in 2024-2025, product and store (uniform);
quantity 1-5; amount = quantity x unit price (whole rupees)."""
import csv, random, sqlite3, sys
from datetime import date, timedelta

def build(n):
    random.seed(42)
    days = [date(2024,1,1)+timedelta(i) for i in range(731)]
    dates = [(i,d.year,f"{d.year}-Q{(d.month-1)//3+1}",f"{d:%Y-%m}") for i,d in enumerate(days)]
    items = {"Electronics":[("Phone",15000),("Laptop",55000),("Headset",2000)],
             "Grocery":[("Rice",60),("Oil",150),("Tea",250)],
             "Clothing":[("Shirt",800),("Saree",2500),("Jeans",1500)]}
    products = [(i,c,p,pr) for i,(c,p,pr) in enumerate((c,p,pr) for c,l in items.items() for p,pr in l)]
    cities = {"South":["Chennai","Bengaluru"],"North":["Delhi","Jaipur"],"West":["Mumbai","Pune"]}
    stores = [(i,r,c) for i,(r,c) in enumerate((r,c) for r,l in cities.items() for c in l)]
    db = sqlite3.connect("warehouse.db")
    for name,cols,rows in [("dim_date","date_id,year,quarter,month",dates),
            ("dim_product","product_id,category,product,price",products),
            ("dim_store","store_id,region,city",stores),
            ("fact_sales","sale_id,date_id,product_id,store_id,quantity,amount",None)]:
        if rows is None:
            def facts():
                for i in range(n):
                    d,p,s,q = random.randrange(731),random.randrange(9),random.randrange(6),random.randint(1,5)
                    yield i,d,p,s,q,q*products[p][3]
            rows = facts()
        with open(name+".csv","w",newline="") as f:
            w = csv.writer(f); w.writerow(cols.split(",")); w.writerows(rows)
        db.execute(f"DROP TABLE IF EXISTS {name}")
        key = cols.split(",")[0]
        db.execute(f"CREATE TABLE {name}({cols.replace(key,key+' INTEGER PRIMARY KEY',1)})")
        with open(name+".csv") as f:
            r = csv.reader(f); next(r)
            db.executemany(f"INSERT INTO {name} VALUES({','.join('?'*len(cols.split(',')))})", r)
    db.commit(); db.close()

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv)>1 else 10000
    build(n); print(f"Loaded {n:,} fact rows into warehouse.db")

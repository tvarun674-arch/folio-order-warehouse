import os, json, sqlite3, zipfile
from pathlib import Path
import pandas as pd
import numpy as np

root = Path(os.getenv("DATA_DIR", "."))
db = sqlite3.connect("work.sqlite")


def save(df, name):
    df.to_sql(name, db, index=False, if_exists="replace", chunksize=5000)


def sql(query):
    return pd.read_sql_query(query, db)


def publish(frame):
    assert len(frame) and not frame.isna().any().any()
    save(frame, "report")
    Path("report.tmp").write_text(frame.to_json(orient="records", double_precision=3))
    Path("report.tmp").replace("report.json")
    print(frame.shape, frame.head(2))


def load(table):
    with zipfile.ZipFile(root / "orders.zip") as z:
        return pd.read_csv(z.open("olist_" + table + "_dataset.csv"))


for table in ("orders", "order_items", "order_payments", "customers"):
    save(load(table), table)
# Each input is reduced to order grain before joining split payments.
db.executescript("""
drop table if exists fact;
create table fact as
with i as (select order_id,sum(round((price+freight_value)*100)) due from order_items group by order_id),
p as (select order_id,sum(round(payment_value*100)) paid from order_payments group by order_id)
select o.order_id,o.customer_id,substr(order_purchase_timestamp,1,7) month,
order_status status,coalesce(due,0) due,coalesce(paid,0) paid
from orders o left join i using(order_id) left join p using(order_id);
create unique index grain on fact(order_id);
""")
publish(sql("""select customer_state state,status,count(*) orders,sum(due)/100.0 billed,
sum(paid)/100.0 received,sum(abs(due-paid)>1) exceptions from fact
join customers using(customer_id) group by state,status order by orders desc"""))

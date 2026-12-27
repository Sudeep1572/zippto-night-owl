"""Usage: python run.py <folder with the dataset CSVs>"""
import sqlite3, sys, re, pandas as pd
D=sys.argv[1]; db=sqlite3.connect(':memory:')
for t,f in [('raw_orders','orders'),('stores','stores'),('rider','cost_rider_by_hour'),('experiment','experiment_assignment')]:
    pd.read_csv(f'{D}/{f}.csv',dtype={'is_test':str,'night_enabled':str}).to_sql(t,db,index=False)
db.execute('CREATE INDEX ie ON experiment(customer_id)')
db.executescript(open('sql/01_clean.sql').read())
for block in re.split(r'(?m)^(?=-- Q)',open('sql/02_questions.sql').read()):
    if block.strip():
        print(block.split('\n')[0]); print(pd.read_sql(block,db).to_string(index=False))
q=lambda s:pd.read_sql(s,db)
pd.read_sql('SELECT order_id,customer_id,store_id,city,day,hour,night,post,grp,gmv,discount,refund,on_time,net_rev,rider,packaging,store_cost,cm FROM econ',db).drop(columns='order_id').round(2).to_csv('dashboard/orders.csv.gz',index=False)

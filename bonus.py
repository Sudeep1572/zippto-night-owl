import sys, re, sqlite3, numpy as np, pandas as pd
exec(open('run.py').read().split('for block in re.split')[0])
q=lambda s:pd.read_sql(s,db)
print(q("select city,grp,count(*) n,count(distinct store_id||day) sn,avg(cm) cm,avg(net_rev-rider-packaging) before_store from econ where night=1 group by 1,2"))
print(q("select hour,count(*) n,avg(cm) cm from econ where night=1 group by 1"))
print(q("""with a as (select distinct customer_id from econ where night=1) select a.customer_id is not null night_user,grp,
 count(distinct e.customer_id) users, sum(night=0 and post=0)*1.0/count(distinct e.customer_id) pre, sum(night=0 and post=1)*1.0/count(distinct e.customer_id) post from econ e left join a using(customer_id) group by 1,2"""))
x=q("select day,count(*) n from econ where night=1 group by 1");x['d']=pd.to_datetime(x.day)
dow=x.tail(28).groupby(x.d.dt.dayofweek).n.mean();print(dow.round(0).to_dict(),dow.sum())
wk=x.n.values.reshape(8,7).sum(1);print(wk)
import numpy as np
bt=x.iloc[-35:-7];p=bt.groupby(bt.d.dt.dayofweek).n.mean();h=x.iloc[-7:];print('backtest MAPE',np.mean(abs(h.d.dt.dayofweek.map(p)-h.n)/h.n)*100)

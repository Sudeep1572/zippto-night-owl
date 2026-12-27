import sqlite3, sys, re, pandas as pd
exec(open('run.py').read().split('for block in re.split')[0])
q=lambda s:pd.read_sql(s,db)
print(q("select count(*),sum(cost) from store_nights where n=0"))
for s in ["select count(*) raw,sum(lower(is_test)='true') test from raw_orders","select status,lower(is_test) t,count(*) from dedup group by 1,2",
"select post,night,count(*) n,avg(net_rev) rev,avg(rider) rider,avg(store_cost) sc,avg(cm) cm,sum(cm) tot,avg(discount) disc,avg(refund) rf,avg(cm-0.22*refund) cm_r22,avg(cm-refund) cm_full from econ group by 1,2",
"select case when hour<4 then '00-04' when hour<12 then '06-12' when hour<17 then '12-17' when hour<22 then '17-22' else '22-24' end band,city,count(*) n,round(avg(cm),2) cm from econ where post=1 group by 1,2"]:
    try: print(q(s).to_string(index=False))
    except Exception as ex: print(ex)
import numpy as np
from scipy import stats
e=q("select * from experiment"); o=q("select * from econ")
def agg(x): return x.groupby('customer_id').agg(n=('gmv','size'),gmv=('gmv','sum'),cm=('net_rev','sum'),r=('rider','sum'),p=('packaging','sum'))
pre=agg(o[o.post==0]); night=agg(o[(o.post==1)&(o.night==1)]); day=agg(o[(o.post==1)&(o.night==0)]); al=agg(o[o.post==1])
u=e[['customer_id','experiment_group']].set_index('customer_id')
def vm(a): return a.cm-a.r-a.p
m=pd.DataFrame(index=u.index); m['g']=u.experiment_group
m['pre_orders']=pre.n; m['pre_gmv']=pre.gmv; m['conv']=(night.n>0).astype(float); m['night_orders']=night.n; m['day_orders']=day.n; m['all_orders']=al.n; m['night_vm']=vm(night); m['all_vm']=vm(al)
m=m.fillna(0)
def test(c,d=m):
    a=d[d.g=='free_delivery'][c];b=d[d.g=='control'][c];df=a.mean()-b.mean();se=np.sqrt(a.var()/len(a)+b.var()/len(b))
    return [c,b.mean(),a.mean(),df,df-1.96*se,df+1.96*se,df/b.mean()*100,2*stats.norm.sf(abs(df/se))]
cols=['metric','control','free','diff','lo','hi','lift%','p']
print(pd.DataFrame([test(c) for c in m.columns[1:]],columns=cols).to_string(index=False))
c=e.experiment_group.value_counts();print('SRM p',stats.chisquare(c).pvalue,c.to_dict())
cu=pd.read_csv(D+'/customers.csv').merge(e);print('city p',stats.chi2_contingency(pd.crosstab(cu.city,cu.experiment_group)).pvalue,'signup p',stats.ks_2samp(*[g.signup_date for _,g in cu.assign(signup_date=pd.to_datetime(cu.signup_date).astype('int64')).groupby('experiment_group')]).pvalue)
# per night order (ratio metrics, clustered by user)
nm=night.join(u)
for c_,num in [('aov',nm.gmv),('vm_order',vm(nm))]:
    out={}
    for g,x in nm.groupby('experiment_group'):
        y=num[x.index];R=y.sum()/x.n.sum();out[g]=(R,(y-R*x.n).var()/len(x)/x.n.mean()**2)
    df=out['free_delivery'][0]-out['control'][0];se=(out['free_delivery'][1]+out['control'][1])**.5
    print(c_,out['control'][0],out['free_delivery'][0],df,df-1.96*se,df+1.96*se,2*stats.norm.sf(abs(df/se)))
n=o[(o.post==1)&(o.night==1)].copy();n['wk']=(pd.to_datetime(n.day)-pd.Timestamp('2026-09-28')).dt.days//7+1
sz=c
w=n.groupby(['wk','grp']).size().unstack()/sz;w['lift%']=(w.free_delivery/w.control-1)*100;print(w)
W=[]
for k,x in n.groupby('wk'):
    m['w']=agg(x).n;m['w']=m.w.fillna(0);W.append([k]+test('w')[3:6])
print(W)

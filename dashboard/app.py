import pandas as pd, streamlit as st
from pathlib import Path
st.set_page_config(page_title="Zippto Night Owl",layout="wide")
@st.cache_data
def load():
    d=pd.read_csv(Path(__file__).parent/"orders.csv.gz",parse_dates=["day"])
    d["week"]=(d.day-pd.Timestamp("2026-08-03")).dt.days//7+1
    d["band"]=pd.cut(d.hour,[-1,3,11,16,21,23],labels=["00-04","06-12","12-17","17-22","22-24"]).astype(str)
    return d
d=load(); st.title("Zippto Night Owl")
st.caption("Cleaned delivered orders, IST. Night launched in week 9 (28 Sep 2026). CM excludes refunds, per the cost sheet.")
def pick(label,col):
    o=sorted(d[col].dropna().unique()); s=st.sidebar.multiselect(label,o); return s or o
w=st.sidebar.slider("Week",1,16,(9,16))
f=d[d.city.isin(pick("City","city"))&d.band.isin(pick("Hour band","band"))&d.grp.isin(pick("Experiment group","grp"))&d.week.between(*w)]
if f.empty: st.warning("No orders for these filters."); st.stop()
def kpi(x):
    return {"Orders":len(x),"GMV (Rs)":x.gmv.sum(),"AOV (Rs)":x.gmv.mean(),"CM/order (Rs)":x.cm.mean(),
      "Repeat %":100*(x.customer_id.value_counts()>=2).mean(),"On-time %":100*x.on_time.mean()}
for c,(k,v) in zip(st.columns(6),kpi(f).items()): c.metric(k,f"{v:,.0f}" if k in("Orders","GMV (Rs)") else f"{v:,.1f}")
def table(col): return pd.DataFrame({k:kpi(x) for k,x in f.groupby(col)}).T.round(1)
m=st.selectbox("Trend metric",list(kpi(f)))
t=f.assign(t=f.night.map({1:"night",0:"day"}))
st.line_chart(pd.DataFrame({(n,wk):kpi(x)[m] for (wk,n),x in t.groupby(["week","t"])},index=[0]).T[0].unstack(0))
st.subheader("Drill down")
by=st.radio("Group by",["city","band","week","grp"],horizontal=True); st.dataframe(table(by))
c=st.selectbox("City → store",sorted(f.city.unique())); g=f[f.city==c]
st.dataframe(pd.DataFrame({k:kpi(x) for k,x in g.groupby("store_id")}).T.round(1))
s=st.selectbox("Store → hour",sorted(g.store_id.unique()))
st.dataframe(pd.DataFrame({k:kpi(x) for k,x in g[g.store_id==s].groupby("hour")}).T.round(1))

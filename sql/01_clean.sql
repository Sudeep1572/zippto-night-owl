-- UTC (legacy_pos) -> IST, normalise city
CREATE TABLE std AS SELECT order_id,customer_id,store_id,status,gmv,discount,delivery_fee,promo_code,promised_minutes,delivered_minutes,is_test,source_system,
 CASE WHEN source_system='legacy_pos' THEN datetime(replace(replace(created_at,'T',' '),'Z',''),'+330 minutes') ELSE datetime(created_at) END AS ist,
 CASE lower(trim(city)) WHEN 'bombay' THEN 'Mumbai' WHEN 'mumbai' THEN 'Mumbai' WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru'
  WHEN 'bengaluru' THEN 'Bengaluru' WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram' WHEN 'hyd' THEN 'Hyderabad' WHEN 'hyderabad' THEN 'Hyderabad' END AS city
FROM raw_orders;
-- one row per order_id + status (copies agree on every business field)
CREATE TABLE dedup AS SELECT * FROM (SELECT *,row_number() OVER (PARTITION BY order_id,status ORDER BY source_system) rn FROM std) WHERE rn=1;
CREATE TABLE refunds AS SELECT substr(order_id,1,length(order_id)-2) order_id,-sum(gmv) refund FROM dedup WHERE status='REFUNDED' AND lower(is_test)='false' GROUP BY 1;
CREATE TABLE orders AS SELECT d.order_id,d.customer_id,d.store_id,d.city,d.ist,date(d.ist) day,CAST(strftime('%H',d.ist) AS INT) hour,
 CAST(strftime('%H',d.ist) AS INT)<4 AS night, d.ist>='2026-09-28' AS post, d.gmv,d.discount,d.delivery_fee,
 d.delivered_minutes<=d.promised_minutes AS on_time, coalesce(r.refund,0) refund, e.experiment_group grp
FROM dedup d LEFT JOIN refunds r USING(order_id) LEFT JOIN experiment e USING(customer_id)
WHERE d.status='DELIVERED' AND lower(d.is_test)='false';
-- 896 store-nights since launch, including any with zero orders
CREATE TABLE store_nights AS WITH RECURSIVE n(day) AS (SELECT '2026-09-28' UNION ALL SELECT date(day,'+1 day') FROM n WHERE day<'2026-11-22')
 SELECT s.store_id,s.city,n.day,2300.0 cost,(SELECT count(*) FROM orders o WHERE 0) n FROM stores s CROSS JOIN n WHERE lower(s.night_enabled) IN ('true','1');
CREATE INDEX ix ON orders(store_id,day,night);
UPDATE store_nights SET n=(SELECT count(*) FROM orders o WHERE o.store_id=store_nights.store_id AND o.day=store_nights.day AND o.night=1);
CREATE TABLE econ AS SELECT o.*, 0.22*(o.gmv-o.discount)+o.delivery_fee net_rev, c.rider_cost_per_order rider, 7.0 packaging,
 CASE WHEN o.night=1 AND o.post=1 THEN s.cost/s.n ELSE 0 END store_cost
FROM orders o JOIN rider c ON c.hour=o.hour LEFT JOIN store_nights s ON s.store_id=o.store_id AND s.day=o.day;
ALTER TABLE econ ADD COLUMN cm REAL; UPDATE econ SET cm=net_rev-rider-packaging-store_cost;

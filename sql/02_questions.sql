-- Q1
SELECT count(*) FROM orders;
-- Q2
SELECT city,round(sum(gmv-refund),2) net_gmv FROM orders WHERE post=1 GROUP BY 1 ORDER BY 2 DESC;
-- Q3
SELECT round(100.0*avg(night),2) FROM orders WHERE post=1;
-- Q4
SELECT night,round(avg(gmv),2) FROM orders WHERE post=1 GROUP BY 1;
-- Q5
SELECT night,round(100.0*avg(on_time),2) FROM orders WHERE post=1 GROUP BY 1;
-- Q6  (store-nights with zero orders are added to the night total)
SELECT night,round((sum(cm) - CASE WHEN night=1 THEN (SELECT coalesce(sum(cost),0) FROM store_nights WHERE n=0) ELSE 0 END)/count(*),2) FROM econ WHERE post=1 GROUP BY night;
-- Q7
SELECT city,round((sum(cm)-(SELECT coalesce(sum(cost),0) FROM store_nights s WHERE s.n=0 AND s.city=econ.city))/count(*),2) m FROM econ WHERE post=1 AND night=1 GROUP BY city ORDER BY m;
-- Q8
SELECT round(100.0*avg(c>=2),2) FROM (SELECT customer_id,count(*) c FROM orders WHERE post=1 AND night=1 GROUP BY 1);
-- Q9
SELECT night,round(100.0*sum(refund)/sum(gmv),2) FROM orders WHERE post=1 GROUP BY 1;
-- Q10
SELECT (SELECT count(*) FROM raw_orders)-(SELECT count(*) FROM dedup);
-- Q11
SELECT count(*) FROM raw_orders WHERE created_at LIKE '%Z';
-- Q12
SELECT e.experiment_group,count(o.order_id) night_orders,count(DISTINCT e.customer_id) users,round(1.0*count(o.order_id)/count(DISTINCT e.customer_id),4) per_user
FROM experiment e LEFT JOIN orders o ON o.customer_id=e.customer_id AND o.night=1 AND o.post=1 GROUP BY 1;

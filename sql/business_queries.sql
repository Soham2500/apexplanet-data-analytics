-- 1. Top five products by sales: SELECT, GROUP BY, ORDER BY, LIMIT
SELECT product_name, ROUND(SUM(sales), 2) AS total_sales
FROM orders
GROUP BY product_name
ORDER BY total_sales DESC
LIMIT 5;

-- 2. Top five products by profit
SELECT product_name, ROUND(SUM(profit), 2) AS total_profit
FROM orders
GROUP BY product_name
ORDER BY total_profit DESC
LIMIT 5;

-- 3. Monthly sales trend
SELECT substr(order_date, 1, 7) AS order_month,
       ROUND(SUM(sales), 2) AS total_sales
FROM orders
GROUP BY substr(order_date, 1, 7)
ORDER BY order_month;

-- 4. Monthly profit trend
SELECT substr(order_date, 1, 7) AS order_month,
       ROUND(SUM(profit), 2) AS total_profit
FROM orders
GROUP BY substr(order_date, 1, 7)
ORDER BY order_month;

-- 5. Sales by category
SELECT category, ROUND(SUM(sales), 2) AS total_sales
FROM orders
GROUP BY category
ORDER BY total_sales DESC;

-- 6. Profit by sub-category with HAVING
SELECT sub_category, ROUND(SUM(profit), 2) AS total_profit
FROM orders
GROUP BY sub_category
HAVING SUM(profit) < 0
ORDER BY total_profit;

-- 7. Sales by region and manager: LEFT JOIN
SELECT o.region, rm.person AS regional_manager,
       ROUND(SUM(o.sales), 2) AS total_sales
FROM orders o
LEFT JOIN region_managers rm ON o.region = rm.region
GROUP BY o.region, rm.person
ORDER BY total_sales DESC;

-- 8. Highest-value customers with a subquery
SELECT customer_name, total_sales, order_count
FROM (
    SELECT customer_name,
           ROUND(SUM(sales), 2) AS total_sales,
           COUNT(DISTINCT order_id) AS order_count
    FROM orders
    GROUP BY customer_name
)
WHERE total_sales > (SELECT AVG(total_sales) FROM customer_value)
ORDER BY total_sales DESC
LIMIT 20;

-- 9. Returned orders by region: INNER JOIN
SELECT o.region, COUNT(DISTINCT o.order_id) AS returned_orders
FROM orders o
INNER JOIN returns r ON o.order_id = r.order_id
WHERE lower(r.returned) = 'yes'
GROUP BY o.region
ORDER BY returned_orders DESC;

-- 10. Customer spend segmentation using CASE
SELECT customer_name, total_sales,
       CASE
           WHEN total_sales >= 10000 THEN 'High value'
           WHEN total_sales >= 5000 THEN 'Medium value'
           ELSE 'Standard value'
       END AS value_segment
FROM customer_value
ORDER BY total_sales DESC;

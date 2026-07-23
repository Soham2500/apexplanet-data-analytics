CREATE VIEW IF NOT EXISTS category_performance AS
SELECT category,
       ROUND(SUM(sales), 2) AS total_sales,
       ROUND(SUM(profit), 2) AS total_profit,
       COUNT(DISTINCT order_id) AS order_count
FROM orders
GROUP BY category;

-- CTE and RANK: products ranked within each category.
WITH product_totals AS (
    SELECT category, product_name,
           SUM(sales) AS total_sales,
           SUM(profit) AS total_profit
    FROM orders
    GROUP BY category, product_name
),
ranked AS (
    SELECT *,
           RANK() OVER (PARTITION BY category ORDER BY total_sales DESC) AS sales_rank
    FROM product_totals
)
SELECT * FROM ranked WHERE sales_rank <= 5
ORDER BY category, sales_rank;

-- ROW_NUMBER: most recent order for every customer.
WITH customer_orders AS (
    SELECT customer_id, customer_name, order_id, order_date, sales,
           ROW_NUMBER() OVER (
               PARTITION BY customer_id
               ORDER BY order_date DESC, order_id DESC
           ) AS row_number
    FROM orders
)
SELECT * FROM customer_orders WHERE row_number = 1;

-- LAG and LEAD: monthly change and next-month comparison.
WITH monthly AS (
    SELECT substr(order_date, 1, 7) AS order_month,
           SUM(sales) AS total_sales
    FROM orders
    GROUP BY substr(order_date, 1, 7)
)
SELECT order_month,
       ROUND(total_sales, 2) AS total_sales,
       ROUND(LAG(total_sales) OVER (ORDER BY order_month), 2) AS previous_month_sales,
       ROUND(LEAD(total_sales) OVER (ORDER BY order_month), 2) AS next_month_sales,
       ROUND(total_sales - LAG(total_sales) OVER (ORDER BY order_month), 2) AS month_over_month_change
FROM monthly
ORDER BY order_month;

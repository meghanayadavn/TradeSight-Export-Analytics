
-- 1. Total number of orders
SELECT COUNT(*) AS total_orders
FROM b2b_orders;


-- 2. Total business value
SELECT SUM(total_value_inr) AS total_revenue_inr
FROM b2b_orders;


-- 3. Average order value
SELECT AVG(total_value_inr) AS average_order_value
FROM b2b_orders;


-- 4. Total buyers
SELECT COUNT(DISTINCT buyer_id) AS unique_buyers
FROM b2b_orders;


-- 5. Total sellers
SELECT COUNT(DISTINCT seller_id) AS unique_sellers
FROM b2b_orders;


-- 6. Sales by product category
SELECT
    category,
    SUM(total_value_inr) AS category_revenue,
    COUNT(*) AS order_count
FROM b2b_orders
GROUP BY category
ORDER BY category_revenue DESC;


-- 7. Monthly revenue
SELECT
    strftime('%Y-%m', order_date) AS order_month,
    SUM(total_value_inr) AS monthly_revenue
FROM b2b_orders
GROUP BY order_month
ORDER BY order_month;


-- 8. Delivery performance
SELECT
    on_time_delivery,
    COUNT(*) AS order_count
FROM b2b_orders
GROUP BY on_time_delivery;


-- 9. Average delivery duration
SELECT
    AVG(delivery_days) AS average_delivery_days
FROM b2b_orders;


-- 10. Return quantity by category
SELECT
    category,
    SUM(return_qty) AS total_return_quantity
FROM b2b_orders
GROUP BY category
ORDER BY total_return_quantity DESC;


-- 11. Top 10 buyers by revenue
SELECT
    buyer_id,
    SUM(total_value_inr) AS total_revenue
FROM b2b_orders
GROUP BY buyer_id
ORDER BY total_revenue DESC
LIMIT 10;


-- 12. Top 10 sellers by revenue
SELECT
    seller_id,
    SUM(total_value_inr) AS total_revenue
FROM b2b_orders
GROUP BY seller_id
ORDER BY total_revenue DESC
LIMIT 10;

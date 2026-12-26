
-- 1. List all tables
SELECT name
FROM sqlite_master
WHERE type = 'table'
ORDER BY name;

-- 2. Total orders
SELECT COUNT(*) AS total_orders
FROM orders;

-- 3. Order status distribution
SELECT
    status,
    COUNT(*) AS total_orders
FROM orders
GROUP BY status
ORDER BY total_orders DESC;

-- 4. City-wise order distribution
SELECT
    city,
    COUNT(*) AS total_orders
FROM orders
GROUP BY city
ORDER BY total_orders DESC;

-- 5. Delivered orders
SELECT COUNT(*) AS delivered_orders
FROM orders
WHERE status = 'DELIVERED';

-- 6. Hourly order distribution
SELECT
    order_hour_ist,
    COUNT(*) AS total_orders
FROM orders
GROUP BY order_hour_ist
ORDER BY order_hour_ist;

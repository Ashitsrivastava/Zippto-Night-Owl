
-- ZIPPTO NIGHT OWL
-- BUSINESS KPI ANALYSIS
-- Questions 1 to 5

-- Q1. Total delivered orders across all 16 weeks
SELECT
    COUNT(*) AS total_delivered_orders
FROM orders
WHERE status = 'DELIVERED';


-- Q2. City-wise net GMV since launch (28 September 2026)
-- Refund rows have negative GMV.
-- Cancelled orders are excluded.
SELECT
    city,
    ROUND(SUM(gmv), 2) AS net_gmv
FROM orders
WHERE order_date_ist >= '2026-09-28'
  AND status IN ('DELIVERED', 'REFUNDED')
GROUP BY city
ORDER BY net_gmv DESC;


-- Q3. Night order share since launch
-- Night = 00:00 to before 04:00 IST
SELECT
    COUNT(*) AS total_orders,
    SUM(
        CASE
            WHEN order_hour_ist BETWEEN 0 AND 3 THEN 1
            ELSE 0
        END
    ) AS night_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN order_hour_ist BETWEEN 0 AND 3 THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS night_order_share_pct
FROM orders
WHERE order_date_ist >= '2026-09-28';


-- Q4. Average delivered order GMV: Night vs Day
SELECT
    CASE
        WHEN order_hour_ist BETWEEN 0 AND 3 THEN 'Night'
        ELSE 'Day'
    END AS period,
    COUNT(*) AS delivered_orders,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM orders
WHERE order_date_ist >= '2026-09-28'
  AND status = 'DELIVERED'
GROUP BY period
ORDER BY period;


-- Q5. On-time delivery percentage: Night vs Day
SELECT
    CASE
        WHEN order_hour_ist BETWEEN 0 AND 3 THEN 'Night'
        ELSE 'Day'
    END AS period,
    COUNT(*) AS delivered_orders,
    SUM(
        CASE
            WHEN delivered_minutes <= promised_minutes THEN 1
            ELSE 0
        END
    ) AS on_time_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS on_time_pct
FROM orders
WHERE order_date_ist >= '2026-09-28'
  AND status = 'DELIVERED'
GROUP BY period
ORDER BY period;

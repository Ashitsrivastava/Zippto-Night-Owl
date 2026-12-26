
-- ZIPPTO NIGHT OWL
-- DATA QUALITY AND A/B TEST ANALYSIS
-- Questions 10, 11 and 12


-- Q10. Duplicate order rows removed
-- Raw rows minus unique order IDs

SELECT
    COUNT(*) AS raw_order_rows,
    COUNT(DISTINCT order_id) AS unique_order_ids,
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_rows_removed
FROM orders;


-- Q11. Number of raw rows with UTC timestamps
-- Legacy POS timestamps were stored in UTC.
-- App timestamps were stored in IST.
-- This query requires the original raw CSV.

-- This query will be executed separately using Python
-- because raw source_system is not present in the orders table.


-- Q12. Night orders per assigned user
-- ITT analysis: include all assigned customers,
-- including customers with zero Night orders.
-- Exclude orders before assignment timestamp.
-- Night = 00:00 to before 04:00 IST.

WITH eligible_night_orders AS (
    SELECT
        o.customer_id,
        COUNT(*) AS night_orders
    FROM orders o
    INNER JOIN experiment_assignment e
        ON o.customer_id = e.customer_id
    WHERE o.status = 'DELIVERED'
      AND o.order_hour_ist BETWEEN 0 AND 3
      AND o.created_at_utc >= e.assigned_at
    GROUP BY o.customer_id
),

customer_experiment AS (
    SELECT
        e.customer_id,
        e.experiment_group,
        COALESCE(n.night_orders, 0) AS night_orders
    FROM experiment_assignment e
    LEFT JOIN eligible_night_orders n
        ON e.customer_id = n.customer_id
)

SELECT
    experiment_group,
    COUNT(*) AS assigned_users,
    SUM(night_orders) AS total_night_orders,
    ROUND(AVG(night_orders), 4) AS night_orders_per_user
FROM customer_experiment
GROUP BY experiment_group
ORDER BY experiment_group;


-- Q12B. Calculate percentage lift

WITH eligible_night_orders AS (
    SELECT
        o.customer_id,
        COUNT(*) AS night_orders
    FROM orders o
    INNER JOIN experiment_assignment e
        ON o.customer_id = e.customer_id
    WHERE o.status = 'DELIVERED'
      AND o.order_hour_ist BETWEEN 0 AND 3
      AND o.created_at_utc >= e.assigned_at
    GROUP BY o.customer_id
),

customer_experiment AS (
    SELECT
        e.experiment_group,
        COALESCE(n.night_orders, 0) AS night_orders
    FROM experiment_assignment e
    LEFT JOIN eligible_night_orders n
        ON e.customer_id = n.customer_id
),

group_metrics AS (
    SELECT
        experiment_group,
        AVG(night_orders) AS avg_night_orders
    FROM customer_experiment
    GROUP BY experiment_group
)

SELECT
    ROUND(
        100.0 * (
            MAX(CASE WHEN experiment_group = 'free_delivery'
                THEN avg_night_orders END)
            -
            MAX(CASE WHEN experiment_group = 'control'
                THEN avg_night_orders END)
        )
        /
        MAX(CASE WHEN experiment_group = 'control'
            THEN avg_night_orders END),
        2
    ) AS night_order_lift_pct
FROM group_metrics;

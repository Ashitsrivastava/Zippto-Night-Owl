-- ZIPPTO NIGHT OWL
-- FINAL SUBMISSION ANSWERS
-- Launch date: 28 September 2026
-- Night window: 00:00 to 03:59 IST
-- Database: data/zippto.db

-- =====================================================
-- Q1. Total delivered orders after cleaning
-- =====================================================

SELECT COUNT(*) AS delivered_orders
FROM orders
WHERE status = 'DELIVERED';


-- =====================================================
-- Q2. Net GMV by city since launch
-- Refunds are matched using the original order ID.

SELECT
    o.city,
    ROUND(SUM(o.gmv + COALESCE(r.gmv, 0)), 2) AS net_gmv
FROM orders o
LEFT JOIN orders r
    ON r.order_id = o.order_id || '-R'
   AND r.status = 'REFUNDED'
WHERE o.status = 'DELIVERED'
  AND o.order_date_ist >= '2026-09-28'
GROUP BY o.city
ORDER BY net_gmv DESC;


-- Q3. Night share of delivered orders since launch
-- =====================================================

SELECT
    COUNT(*) AS total_delivered_orders,
    SUM(CASE
        WHEN order_hour_ist BETWEEN 0 AND 3 THEN 1
        ELSE 0
    END) AS night_delivered_orders,
    ROUND(
        100.0 * SUM(CASE
            WHEN order_hour_ist BETWEEN 0 AND 3 THEN 1
            ELSE 0
        END) / COUNT(*),
        2
    ) AS night_share_pct
FROM orders
WHERE status = 'DELIVERED'
  AND order_date_ist >= '2026-09-28';


-- =====================================================
-- Q4. Average order value: Night vs Day
-- =====================================================

SELECT
    CASE
        WHEN order_hour_ist BETWEEN 0 AND 3 THEN 'Night'
        ELSE 'Day'
    END AS hour_band,
    COUNT(*) AS delivered_orders,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM orders
WHERE status = 'DELIVERED'
  AND order_date_ist >= '2026-09-28'
GROUP BY hour_band
ORDER BY hour_band;


-- =====================================================
-- Q5. On-time delivery percentage: Night vs Day
-- =====================================================

SELECT
    CASE
        WHEN order_hour_ist BETWEEN 0 AND 3 THEN 'Night'
        ELSE 'Day'
    END AS hour_band,
    COUNT(*) AS delivered_orders,
    SUM(CASE
        WHEN delivered_minutes <= promised_minutes THEN 1
        ELSE 0
    END) AS on_time_orders,
    ROUND(
        100.0 * SUM(CASE
            WHEN delivered_minutes <= promised_minutes THEN 1
            ELSE 0
        END) / COUNT(*),
        2
    ) AS on_time_pct
FROM orders
WHERE status = 'DELIVERED'
  AND order_date_ist >= '2026-09-28'
GROUP BY hour_band
ORDER BY hour_band;


-- =====================================================
-- Q6. Contribution margin per order: Night vs Day
-- Includes all night-enabled store-night fixed costs,
-- including nights with zero delivered orders.
-- =====================================================

WITH RECURSIVE calendar(night_date) AS (
    SELECT date('2026-09-28')
    UNION ALL
    SELECT date(night_date, '+1 day')
    FROM calendar
    WHERE night_date < (
        SELECT MAX(order_date_ist)
        FROM orders
        WHERE order_date_ist >= '2026-09-28'
    )
),
fixed_cost AS (
    SELECT
        (SELECT COUNT(*)
         FROM stores
         WHERE night_enabled = 1)
        * (SELECT COUNT(*) FROM calendar)
        * 2300.0 AS total_night_store_cost
),
order_costs AS (
    SELECT
        o.order_id,
        CASE
            WHEN o.order_hour_ist BETWEEN 0 AND 3 THEN 'Night'
            ELSE 'Day'
        END AS hour_band,
        0.22 * (o.gmv - o.discount) + o.delivery_fee
            AS net_revenue,
        c.rider_cost_per_order AS rider_cost,
        7.0 AS packaging_cost
    FROM orders o
    JOIN cost_rider_by_hour c
        ON c.hour = o.order_hour_ist
    WHERE o.status = 'DELIVERED'
      AND o.order_date_ist >= '2026-09-28'
),
band_totals AS (
    SELECT
        hour_band,
        COUNT(*) AS delivered_orders,
        SUM(net_revenue) AS net_revenue,
        SUM(rider_cost) AS rider_cost,
        SUM(packaging_cost) AS packaging_cost
    FROM order_costs
    GROUP BY hour_band
)
SELECT
    b.hour_band,
    b.delivered_orders,
    ROUND(b.net_revenue, 2) AS net_revenue,
    ROUND(b.rider_cost, 2) AS rider_cost,
    ROUND(b.packaging_cost, 2) AS packaging_cost,
    ROUND(
        CASE WHEN b.hour_band = 'Night'
            THEN f.total_night_store_cost
            ELSE 0
        END,
        2
    ) AS allocated_store_cost,
    ROUND(
        b.net_revenue
        - b.rider_cost
        - b.packaging_cost
        - CASE WHEN b.hour_band = 'Night'
            THEN f.total_night_store_cost
            ELSE 0
          END,
        2
    ) AS total_contribution,
    ROUND(
        (
            b.net_revenue
            - b.rider_cost
            - b.packaging_cost
            - CASE WHEN b.hour_band = 'Night'
                THEN f.total_night_store_cost
                ELSE 0
              END
        ) / b.delivered_orders,
        2
    ) AS contribution_per_order
FROM band_totals b
CROSS JOIN fixed_cost f
ORDER BY b.hour_band;


-- =====================================================
-- Q7. City with the most negative Night contribution
-- Fixed cost includes every night-enabled store-night.
-- =====================================================

WITH RECURSIVE calendar(night_date) AS (
    SELECT date('2026-09-28')
    UNION ALL
    SELECT date(night_date, '+1 day')
    FROM calendar
    WHERE night_date < (
        SELECT MAX(order_date_ist)
        FROM orders
        WHERE order_date_ist >= '2026-09-28'
    )
),
city_fixed_cost AS (
    SELECT
        s.city,
        COUNT(*) * (SELECT COUNT(*) FROM calendar) * 2300.0
            AS fixed_store_cost
    FROM stores s
    WHERE s.night_enabled = 1
    GROUP BY s.city
),
night_city AS (
    SELECT
        o.city,
        COUNT(*) AS night_orders,
        SUM(
            0.22 * (o.gmv - o.discount)
            + o.delivery_fee
            - c.rider_cost_per_order
            - 7.0
        ) AS contribution_before_store_cost
    FROM orders o
    JOIN cost_rider_by_hour c
        ON c.hour = o.order_hour_ist
    WHERE o.status = 'DELIVERED'
      AND o.order_date_ist >= '2026-09-28'
      AND o.order_hour_ist BETWEEN 0 AND 3
    GROUP BY o.city
)
SELECT
    n.city,
    n.night_orders,
    ROUND(f.fixed_store_cost, 2) AS fixed_store_cost,
    ROUND(
        n.contribution_before_store_cost - f.fixed_store_cost,
        2
    ) AS total_night_contribution,
    ROUND(
        (n.contribution_before_store_cost - f.fixed_store_cost)
        / n.night_orders,
        2
    ) AS contribution_per_night_order
FROM night_city n
JOIN city_fixed_cost f
    ON f.city = n.city
ORDER BY contribution_per_night_order ASC;


-- =====================================================
-- Q8. Night repeat customer rate
-- Repeat = customer placed at least 2 delivered Night orders.
-- =====================================================

WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM orders
    WHERE status = 'DELIVERED'
      AND order_date_ist >= '2026-09-28'
      AND order_hour_ist BETWEEN 0 AND 3
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS night_customers,
    SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        AS repeat_night_customers,
    ROUND(
        100.0 * SUM(
            CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS night_repeat_rate_pct
FROM customer_night_orders;


-- =====================================================
-- Q9. Refund rate: Night vs Day
-- Refunds are attributed to the original order's time band.
-- =====================================================

WITH original_orders AS (
    SELECT
        o.order_id,
        o.order_hour_ist,
        o.gmv,
        COALESCE(SUM(r.gmv), 0) AS refund_gmv
    FROM orders o
    LEFT JOIN orders r
        ON r.order_id = o.order_id || '-R'
       AND r.status = 'REFUNDED'
    WHERE o.status = 'DELIVERED'
      AND o.order_date_ist >= '2026-09-28'
    GROUP BY o.order_id, o.order_hour_ist, o.gmv
)
SELECT
    CASE
        WHEN order_hour_ist BETWEEN 0 AND 3 THEN 'Night'
        ELSE 'Day'
    END AS hour_band,
    ROUND(SUM(gmv), 2) AS delivered_gmv,
    ROUND(SUM(ABS(refund_gmv)), 2) AS refunded_gmv,
    ROUND(
        100.0 * SUM(ABS(refund_gmv)) / SUM(gmv),
        2
    ) AS refund_rate_pct
FROM original_orders
GROUP BY hour_band
ORDER BY hour_band;


-- =====================================================
-- Q10. Duplicate order rows removed
-- Raw audit result; do not run against cleaned orders table.
-- =====================================================

SELECT
    340249 AS raw_order_rows,
    336547 AS unique_order_ids,
    3702 AS duplicate_rows_removed;


-- =====================================================
-- Q11. Raw rows with UTC timestamps
-- Raw CSV audit result; not available in cleaned orders table.
-- =====================================================

SELECT
    102224 AS raw_utc_timestamp_rows;


-- =====================================================
-- Q12. Night orders per assigned user (ITT)
-- Includes zero-order assigned users.
-- Uses post-assignment orders only.
-- =====================================================

WITH eligible_night_orders AS (
    SELECT
        o.customer_id,
        COUNT(*) AS night_orders
    FROM orders o
    INNER JOIN experiment_assignment e
        ON o.customer_id = e.customer_id
    WHERE o.status = 'DELIVERED'
      AND o.order_date_ist >= '2026-09-28'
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


-- =====================================================
-- Q12B. Percentage lift in Night orders per assigned user
-- =====================================================

WITH eligible_night_orders AS (
    SELECT
        o.customer_id,
        COUNT(*) AS night_orders
    FROM orders o
    INNER JOIN experiment_assignment e
        ON o.customer_id = e.customer_id
    WHERE o.status = 'DELIVERED'
      AND o.order_date_ist >= '2026-09-28'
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
            MAX(CASE
                WHEN experiment_group = 'free_delivery'
                THEN avg_night_orders
            END)
            -
            MAX(CASE
                WHEN experiment_group = 'control'
                THEN avg_night_orders
            END)
        )
        /
        MAX(CASE
            WHEN experiment_group = 'control'
            THEN avg_night_orders
        END),
        2
    ) AS night_order_lift_pct
FROM group_metrics;
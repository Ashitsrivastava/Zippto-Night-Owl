-- ZIPPTO NIGHT OWL
-- M2: CITY x HOUR PROFITABILITY
-- Refund-adjusted contribution
-- Includes zero-order night-enabled store-nights.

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
hourly_orders AS (
    SELECT
        o.city,
        o.order_hour_ist AS hour,
        COUNT(*) AS delivered_orders,
        SUM(0.22 * (o.gmv - o.discount) + o.delivery_fee)
            AS net_revenue,
        SUM(0.22 * COALESCE(r.gmv, 0))
            AS refund_impact,
        SUM(c.rider_cost_per_order) AS rider_cost,
        COUNT(*) * 7.0 AS packaging_cost
    FROM orders o
    LEFT JOIN orders r
        ON r.order_id = o.order_id || '-R'
       AND r.status = 'REFUNDED'
    JOIN cost_rider_by_hour c
        ON c.hour = o.order_hour_ist
    WHERE o.status = 'DELIVERED'
      AND o.order_date_ist >= '2026-09-28'
    GROUP BY o.city, o.order_hour_ist
),
city_night_totals AS (
    SELECT
        city,
        SUM(delivered_orders) AS total_night_orders
    FROM hourly_orders
    WHERE hour BETWEEN 0 AND 3
    GROUP BY city
),
city_hours AS (
    SELECT
        city,
        hour
    FROM (SELECT DISTINCT city FROM stores)
    CROSS JOIN (
        SELECT 0 AS hour UNION ALL SELECT 1
        UNION ALL SELECT 2 UNION ALL SELECT 3
        UNION ALL SELECT 4 UNION ALL SELECT 5
        UNION ALL SELECT 6 UNION ALL SELECT 7
        UNION ALL SELECT 8 UNION ALL SELECT 9
        UNION ALL SELECT 10 UNION ALL SELECT 11
        UNION ALL SELECT 12 UNION ALL SELECT 13
        UNION ALL SELECT 14 UNION ALL SELECT 15
        UNION ALL SELECT 16 UNION ALL SELECT 17
        UNION ALL SELECT 18 UNION ALL SELECT 19
        UNION ALL SELECT 20 UNION ALL SELECT 21
        UNION ALL SELECT 22 UNION ALL SELECT 23
    )
)
SELECT
    ch.city,
    ch.hour,
    CASE
        WHEN ch.hour BETWEEN 0 AND 3 THEN 'Night'
        ELSE 'Day'
    END AS hour_band,
    COALESCE(h.delivered_orders, 0) AS delivered_orders,
    ROUND(COALESCE(h.net_revenue, 0), 2) AS net_revenue,
    ROUND(COALESCE(h.refund_impact, 0), 2) AS refund_impact,
    ROUND(COALESCE(h.rider_cost, 0), 2) AS rider_cost,
    ROUND(COALESCE(h.packaging_cost, 0), 2) AS packaging_cost,
    ROUND(
        CASE
            WHEN ch.hour BETWEEN 0 AND 3
             AND nt.total_night_orders > 0
            THEN fc.fixed_store_cost
                 * COALESCE(h.delivered_orders, 0)
                 / nt.total_night_orders
            ELSE 0
        END, 2
    ) AS allocated_store_cost,
    ROUND(
        COALESCE(h.net_revenue, 0)
        + COALESCE(h.refund_impact, 0)
        - COALESCE(h.rider_cost, 0)
        - COALESCE(h.packaging_cost, 0)
        - CASE
            WHEN ch.hour BETWEEN 0 AND 3
             AND nt.total_night_orders > 0
            THEN fc.fixed_store_cost
                 * COALESCE(h.delivered_orders, 0)
                 / nt.total_night_orders
            ELSE 0
          END, 2
    ) AS total_contribution,
    ROUND(
        CASE
            WHEN COALESCE(h.delivered_orders, 0) > 0
            THEN (
                COALESCE(h.net_revenue, 0)
                + COALESCE(h.refund_impact, 0)
                - COALESCE(h.rider_cost, 0)
                - COALESCE(h.packaging_cost, 0)
                - CASE
                    WHEN ch.hour BETWEEN 0 AND 3
                     AND nt.total_night_orders > 0
                    THEN fc.fixed_store_cost
                         * COALESCE(h.delivered_orders, 0)
                         / nt.total_night_orders
                    ELSE 0
                  END
            ) / h.delivered_orders
        END, 2
    ) AS contribution_per_order
FROM city_hours ch
LEFT JOIN hourly_orders h
    ON h.city = ch.city
   AND h.hour = ch.hour
LEFT JOIN city_fixed_cost fc
    ON fc.city = ch.city
LEFT JOIN city_night_totals nt
    ON nt.city = ch.city
ORDER BY ch.city, ch.hour;

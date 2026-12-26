
-- ZIPPTO NIGHT OWL
-- PROFITABILITY ANALYSIS (Q6-Q9)

-- Q6. Night vs Day contribution margin
-- Revenue = 22% of (GMV - discount) + delivery fee
-- Rider cost is based on order hour.
-- Night store cost will be added separately.

SELECT
    CASE
        WHEN o.order_hour_ist BETWEEN 0 AND 3 THEN 'Night'
        ELSE 'Day'
    END AS period,

    COUNT(*) AS delivered_orders,

    ROUND(SUM(
        0.22 * (o.gmv - o.discount) + o.delivery_fee
    ), 2) AS net_revenue,

    ROUND(SUM(c.rider_cost_per_order), 2) AS rider_cost,

    ROUND(COUNT(*) * 7.0, 2) AS packaging_cost,

    ROUND(
        SUM(
            0.22 * (o.gmv - o.discount) + o.delivery_fee
        )
        - SUM(c.rider_cost_per_order)
        - COUNT(*) * 7.0,
        2
    ) AS contribution_before_store_cost

FROM orders o
JOIN cost_rider_by_hour c
    ON o.order_hour_ist = c.hour

WHERE o.status = 'DELIVERED'
  AND o.order_date_ist >= '2026-09-28'

GROUP BY period
ORDER BY period;


-- Q7. City-wise Night contribution before store cost

SELECT
    o.city,

    COUNT(*) AS night_orders,

    ROUND(SUM(
        0.22 * (o.gmv - o.discount)
        + o.delivery_fee
        - c.rider_cost_per_order
        - 7.0
    ), 2) AS contribution_before_store_cost,

    ROUND(
        AVG(
            0.22 * (o.gmv - o.discount)
            + o.delivery_fee
            - c.rider_cost_per_order
            - 7.0
        ), 2
    ) AS contribution_per_order_before_store_cost

FROM orders o
JOIN cost_rider_by_hour c
    ON o.order_hour_ist = c.hour

WHERE o.status = 'DELIVERED'
  AND o.order_date_ist >= '2026-09-28'
  AND o.order_hour_ist BETWEEN 0 AND 3

GROUP BY o.city
ORDER BY contribution_per_order_before_store_cost ASC;


-- Q8. Night repeat customers

WITH night_customers AS (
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

    SUM(
        CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END
    ) AS repeat_customers,

    ROUND(
        100.0 * SUM(
            CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS repeat_rate_pct

FROM night_customers;


-- Q9. Refund rate: Day vs Night
-- Provisional calculation using refund-row timestamp.

SELECT
    CASE
        WHEN order_hour_ist BETWEEN 0 AND 3 THEN 'Night'
        ELSE 'Day'
    END AS period,

    ROUND(SUM(
        CASE WHEN status = 'DELIVERED' THEN gmv ELSE 0 END
    ), 2) AS delivered_gmv,

    ROUND(ABS(SUM(
        CASE WHEN status = 'REFUNDED' THEN gmv ELSE 0 END
    )), 2) AS refunded_gmv,

    ROUND(
        100.0 * ABS(SUM(
            CASE WHEN status = 'REFUNDED' THEN gmv ELSE 0 END
        ))
        / NULLIF(SUM(
            CASE WHEN status = 'DELIVERED' THEN gmv ELSE 0 END
        ), 0),
        2
    ) AS refund_rate_pct

FROM orders
WHERE order_date_ist >= '2026-09-28'
GROUP BY period
ORDER BY period;

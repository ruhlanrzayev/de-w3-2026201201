-- c) filial uzre ayliq gelirin artim faizi (LAG)
WITH monthly AS (
    SELECT
        b.branch_name,
        d.year,
        d.month,
        SUM(f.revenue) AS revenue
    FROM fact_event AS f
    INNER JOIN dim_branch AS b ON b.branch_key = f.branch_key
    INNER JOIN dim_date AS d ON d.date_key = f.date_key
    GROUP BY b.branch_name, d.year, d.month
),

with_prev AS (
    SELECT
        branch_name,
        year,
        month,
        revenue,
        LAG(revenue) OVER (PARTITION BY branch_name ORDER BY year, month) AS prev_revenue
    FROM monthly
)

SELECT
    branch_name,
    year,
    month,
    revenue,
    prev_revenue,
    ROUND((revenue - prev_revenue) / NULLIF(prev_revenue, 0) * 100, 2) AS growth_pct
FROM with_prev
ORDER BY branch_name, year, month;

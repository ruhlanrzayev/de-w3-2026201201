-- a) filial uzre ayliq hadise sayi ve gelir (CTE ile)
WITH monthly AS (
    SELECT
        b.branch_name,
        d.year,
        d.month,
        COUNT(*) AS event_count,
        SUM(f.revenue) AS revenue
    FROM fact_event AS f
    INNER JOIN dim_branch AS b ON b.branch_key = f.branch_key
    INNER JOIN dim_date AS d ON d.date_key = f.date_key
    GROUP BY b.branch_name, d.year, d.month
)

SELECT
    branch_name,
    year,
    month,
    event_count,
    revenue
FROM monthly
ORDER BY branch_name, year, month;

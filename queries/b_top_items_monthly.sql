-- b) her ayin top-N elementi, gelire gore (DENSE_RANK, :top_n parametrdir)
WITH item_month AS (
    SELECT
        d.year,
        d.month,
        i.item_key,
        i.title,
        SUM(f.revenue) AS revenue,
        SUM(f.quantity) AS tickets
    FROM fact_event AS f
    INNER JOIN dim_item AS i ON i.item_key = f.item_key
    INNER JOIN dim_date AS d ON d.date_key = f.date_key
    GROUP BY d.year, d.month, i.item_key, i.title
),

ranked AS (
    SELECT
        year,
        month,
        title,
        revenue,
        tickets,
        DENSE_RANK() OVER (PARTITION BY year, month ORDER BY revenue DESC) AS rnk
    FROM item_month
)

SELECT
    year,
    month,
    rnk,
    title,
    revenue,
    tickets
FROM ranked
WHERE rnk <= :top_n
ORDER BY year, month, rnk, title;

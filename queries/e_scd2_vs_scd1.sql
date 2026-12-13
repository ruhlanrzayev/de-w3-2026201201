-- e) filial uzre gelir: SCD 2 (hadise anindaki filial) ve SCD 1 (cari filial)
WITH scd2 AS (
    SELECT
        p.branch AS branch_name,
        SUM(f.revenue) AS revenue_scd2
    FROM fact_event AS f
    INNER JOIN dim_person AS p ON p.person_key = f.person_key
    GROUP BY p.branch
),

scd1 AS (
    SELECT
        cur.branch AS branch_name,
        SUM(f.revenue) AS revenue_scd1
    FROM fact_event AS f
    INNER JOIN dim_person AS ver ON ver.person_key = f.person_key
    INNER JOIN dim_person AS cur ON cur.person_id = ver.person_id AND cur.is_current
    GROUP BY cur.branch
)

SELECT
    COALESCE(a.branch_name, b.branch_name) AS branch_name,
    a.revenue_scd2,
    b.revenue_scd1,
    b.revenue_scd1 - a.revenue_scd2 AS diff,
    ROUND((b.revenue_scd1 - a.revenue_scd2) / a.revenue_scd2 * 100, 3) AS diff_pct
FROM scd2 AS a
FULL JOIN scd1 AS b ON b.branch_name = a.branch_name
ORDER BY branch_name;

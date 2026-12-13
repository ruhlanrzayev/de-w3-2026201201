-- SCD 2: en cox versiyasi olan sexsin butun versiyalari (beraberlikde en kicik person_id)
WITH versions AS (
    SELECT
        person_id,
        COUNT(*) AS version_count
    FROM dim_person
    GROUP BY person_id
),

top_person AS (
    SELECT person_id
    FROM versions
    ORDER BY version_count DESC, person_id
    LIMIT 1
)

SELECT
    p.person_key,
    p.person_id,
    p.name,
    p.branch,
    p.plan,
    p.valid_from,
    p.valid_to,
    p.is_current
FROM dim_person AS p
INNER JOIN top_person AS t ON t.person_id = p.person_id
ORDER BY p.valid_from;

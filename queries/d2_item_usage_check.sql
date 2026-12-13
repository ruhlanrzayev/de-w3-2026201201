-- d) yoxlama: her elementin hadise sayinin en azi ve en coxu
WITH per_item AS (
    SELECT
        i.item_id,
        COUNT(f.event_id) AS event_count
    FROM dim_item AS i
    LEFT JOIN fact_event AS f ON f.item_key = i.item_key
    GROUP BY i.item_id
)

SELECT
    COUNT(*) AS item_count,
    MIN(event_count) AS min_events,
    MAX(event_count) AS max_events
FROM per_item;

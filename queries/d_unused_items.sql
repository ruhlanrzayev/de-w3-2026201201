-- d) hec vaxt istifade olunmamis elementler (anti-join)
SELECT
    i.item_key,
    i.item_id,
    i.title
FROM dim_item AS i
LEFT JOIN fact_event AS f ON f.item_key = i.item_key
WHERE f.event_id IS NULL
ORDER BY i.item_id;

-- T01 и T02: две ведомости заказа «Айдентика кофейни».
SELECT f.attempt, f.ordinal, f.slot, r.format AS expected_format,
       f.format AS declared_format, f.version AS file_revision,
       a.version AS approved_revision
FROM delivery_file AS f
LEFT JOIN requirement AS r
  ON r.project_id = f.project_id AND r.slot = f.slot
LEFT JOIN approval AS a ON a.project_id = f.project_id
WHERE f.project_id = 1 AND f.attempt IN (1, 2)
ORDER BY f.attempt, f.ordinal;

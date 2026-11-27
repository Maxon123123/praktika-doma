-- Последние измерения и события исполнительного устройства
SELECT id, source, device_id, metric, zone, timestamp, received_at, value, unit
FROM measurements ORDER BY timestamp DESC LIMIT 20;

SELECT id, source, device_id, zone, timestamp, received_at, state, mode
FROM actuator_events ORDER BY timestamp DESC LIMIT 20;

-- Количество измерений по датчикам и исполнительным устройствам
SELECT device_id, COUNT(*) AS rows_count
FROM measurements GROUP BY device_id ORDER BY device_id;

SELECT device_id, COUNT(*) AS rows_count
FROM actuator_events GROUP BY device_id ORDER BY device_id;

-- Сколько событий FAN-01 по состояниям
SELECT device_id, state, COUNT(*) AS rows_count
FROM actuator_events GROUP BY device_id, state;

PRAGMA quick_check;

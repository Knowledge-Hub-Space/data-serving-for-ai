-- Bảng ngày liên tục mà MetricFlow cần để tính theo tuần, tháng, và để điền ngày trống.
SELECT d::date AS date_day
FROM generate_series('2026-01-01'::date, '2027-12-31'::date, interval '1 day') AS d

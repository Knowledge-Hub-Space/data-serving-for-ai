-- Lab 11: file này CỐ Ý lỗi. Cú pháp đúng, hỏng khi gặp dữ liệu.
DROP TABLE IF EXISTS shop_mart.mart_hourly_orders;
CREATE TABLE shop_mart.mart_hourly_orders AS
SELECT extract(hour FROM to_timestamp(order_ts, 'YYYY-MM-DD HH24:MI:SS')) AS hour, count(*) AS orders
FROM shop_raw.orders
GROUP BY hour;

-- Lab 11: file này CỐ Ý lỗi. Chạy để tạo một task thất bại cho agent tìm.
DROP TABLE IF EXISTS shop_mart.mart_customer_month;
CREATE TABLE shop_mart.mart_customer_month AS
SELECT customer_id, date_trunc('month', order_date)::date AS month, sum(revenue) AS net_revenue
FROM shop_mart.fct_order_item
GROUP BY customer_id, month;

-- Grain: một khách tại cuối một ngày. Dòng của ngày D chỉ dùng các đơn đặt từ ngày D trở về trước,
-- nên đọc lại một ngày cũ sẽ thấy đúng những gì model thấy được vào ngày đó.
WITH days AS (
  SELECT d::date AS snapshot_date
  FROM generate_series('2026-07-01'::date, (SELECT max(order_date) FROM {{ ref('fct_order_item') }}), interval '1 day') AS d
),
orders AS (  -- một dòng mỗi đơn, bỏ đơn huỷ
  SELECT order_id, customer_id, order_date, sum(net_revenue) AS net_revenue
  FROM {{ ref('fct_order_item') }}
  WHERE status <> 'cancelled'
  GROUP BY order_id, customer_id, order_date
)
SELECT
  o.customer_id,
  -- giá trị chốt lúc hết ngày D, tức 0 giờ ngày D+1 giờ Việt Nam
  ((d.snapshot_date + 1)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh') AS feature_ts,
  d.snapshot_date,
  count(*) FILTER (WHERE o.order_date > d.snapshot_date - 30) AS so_don_30_ngay,
  coalesce(sum(o.net_revenue) FILTER (WHERE o.order_date > d.snapshot_date - 30), 0)::bigint AS chi_tieu_30_ngay,
  (d.snapshot_date - max(o.order_date)) AS so_ngay_tu_lan_mua_cuoi,
  count(*) AS tong_so_don
FROM days AS d
JOIN orders AS o ON o.order_date <= d.snapshot_date
GROUP BY o.customer_id, d.snapshot_date

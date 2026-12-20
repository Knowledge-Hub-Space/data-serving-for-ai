-- Grain: một ngày, một kênh. Có đủ mọi ngày, kể cả ngày không có đơn: ngày trống phải hiện ra là 0.
WITH spine AS (
  SELECT d::date AS order_date, c.channel
  FROM generate_series((SELECT min(order_date) FROM {{ ref('fct_order_item') }}),
                       (SELECT max(order_date) FROM {{ ref('fct_order_item') }}), interval '1 day') AS d
  CROSS JOIN (VALUES ('app'), ('web'), ('store')) AS c(channel)
)
SELECT
  s.order_date,
  s.channel,
  count(DISTINCT f.order_id) AS orders,
  COALESCE(sum(f.gross_amount), 0) AS gross_amount,
  COALESCE(sum(f.net_revenue), 0) AS net_revenue
FROM spine AS s
LEFT JOIN {{ ref('fct_order_item') }} AS f ON f.order_date = s.order_date AND f.channel = s.channel
GROUP BY s.order_date, s.channel

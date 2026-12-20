-- Grain: một dòng hàng trong một đơn.
WITH lines AS (
  SELECT
    i.*,
    i.quantity * i.unit_price AS gross_amount,
    sum(i.quantity * i.unit_price) OVER (PARTITION BY i.order_id) AS order_gross
  FROM {{ ref('stg_order_items') }} AS i
),
priced AS (
  SELECT
    l.*,
    o.order_ts,
    o.customer_id,
    o.channel,
    o.status,
    -- giảm giá nằm ở cấp đơn, chia xuống dòng theo tỷ lệ giá trị
    round(o.discount_amount::numeric * l.gross_amount / l.order_gross)::bigint AS line_discount,
    COALESCE(r.refund_amount, 0) AS refund_amount,
    r.order_id IS NOT NULL AS is_returned
  FROM lines AS l
  JOIN {{ ref('stg_orders') }} AS o ON o.order_id = l.order_id
  LEFT JOIN {{ source('shop_raw', 'returns') }} AS r ON r.order_id = l.order_id AND r.line_no = l.line_no
)
SELECT
  order_id,
  line_no,
  order_ts::date AS order_date,
  order_ts,
  customer_id,
  product_id,
  size,
  channel,
  status,
  quantity,
  gross_amount,
  line_discount AS discount_amount,
  refund_amount,
  is_returned,
  -- doanh thu thuần: bỏ đơn huỷ, trừ giảm giá, trừ hoàn tiền
  CASE WHEN status = 'cancelled' THEN 0 ELSE gross_amount - line_discount - refund_amount END AS net_revenue
FROM priced

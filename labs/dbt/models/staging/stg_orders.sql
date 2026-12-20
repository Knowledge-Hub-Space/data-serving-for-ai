-- Đơn hàng: hai định dạng ngày, dòng trùng, và cùng đơn gửi lại ở ngày sau với trạng thái mới.
SELECT DISTINCT ON (order_id)
  order_id,
  customer_id,
  CASE
    WHEN order_ts ~ '^\d{4}-' THEN to_timestamp(order_ts, 'YYYY-MM-DD HH24:MI:SS')::timestamp  -- app, web
    WHEN order_ts ~ '^\d{2}/' THEN to_timestamp(order_ts, 'DD/MM/YYYY HH24:MI')::timestamp      -- cửa hàng, xuất từ Excel
  END AS order_ts,
  channel,
  status,
  discount_amount,
  shipping_fee,
  payment_method
FROM {{ source('shop_raw', 'orders') }}
ORDER BY order_id, dt DESC

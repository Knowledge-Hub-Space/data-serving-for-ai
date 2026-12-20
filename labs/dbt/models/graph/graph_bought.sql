-- Cạnh BOUGHT: mỗi cặp khách và sản phẩm một cạnh, bỏ đơn huỷ.
SELECT customer_id, product_id,
       count(DISTINCT order_id) AS so_don,
       sum(quantity) AS so_luong,
       bool_or(is_returned) AS da_tra,
       max(order_date) AS lan_mua_cuoi
FROM {{ ref('fct_order_item') }}
WHERE status != 'cancelled' AND product_id != 'UNKNOWN'
GROUP BY customer_id, product_id

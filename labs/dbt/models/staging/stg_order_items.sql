-- Dòng hàng: sản phẩm không có trong danh mục gom về UNKNOWN để không mất doanh thu.
SELECT DISTINCT ON (i.order_id, i.line_no)
  i.order_id,
  i.line_no,
  COALESCE(p.product_id, 'UNKNOWN') AS product_id,
  i.size,
  i.quantity,
  i.unit_price
FROM {{ source('shop_raw', 'order_items') }} AS i
LEFT JOIN (SELECT DISTINCT product_id FROM {{ source('shop_raw', 'products') }}) AS p ON p.product_id = i.product_id
ORDER BY i.order_id, i.line_no, i.dt DESC

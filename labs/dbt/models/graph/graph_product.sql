-- Đỉnh Product: bỏ dòng UNKNOWN, vì đó không phải một sản phẩm thật.
SELECT product_id, product_name, category, list_price FROM {{ ref('dim_product') }} WHERE product_id != 'UNKNOWN'

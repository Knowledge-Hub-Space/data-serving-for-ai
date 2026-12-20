-- Cạnh SUPPLIES: nhà cung cấp nào giao sản phẩm nào.
SELECT supplier_id, product_id FROM {{ ref('dim_product') }}
WHERE product_id != 'UNKNOWN' AND supplier_id IS NOT NULL

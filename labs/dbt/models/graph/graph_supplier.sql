-- Đỉnh Supplier.
SELECT DISTINCT supplier_id FROM {{ ref('dim_product') }} WHERE supplier_id IS NOT NULL

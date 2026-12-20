-- Sản phẩm: danh mục viết hoa lẫn lộn, mô tả có rác của nhà cung cấp.
SELECT
  product_id,
  product_name,
  upper(left(category, 1)) || lower(substr(category, 2)) AS category,
  supplier_id,
  trim(replace(replace(description, 'HÀNG MỚI VỀ!!! ', ''), '<br>LH NCC để biết thêm', '')) AS description,
  list_price,
  cost_price,
  launched_at
FROM {{ source('shop_raw', 'products') }}

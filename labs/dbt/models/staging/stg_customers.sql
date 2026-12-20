-- Khách: lấy bản mới nhất, gom các cách viết tên thành phố.
SELECT DISTINCT ON (customer_id)
  customer_id,
  full_name,
  email,
  CASE
    WHEN city IN ('TP.HCM', 'HCM', 'Sài Gòn') THEN 'Hồ Chí Minh'
    WHEN city IN ('HN', 'Ha Noi') THEN 'Hà Nội'
    WHEN city = 'Da Nang' THEN 'Đà Nẵng'
    ELSE city
  END AS city,
  acquisition_source,
  registered_at
FROM {{ source('shop_raw', 'customers') }}
ORDER BY customer_id, updated_at DESC

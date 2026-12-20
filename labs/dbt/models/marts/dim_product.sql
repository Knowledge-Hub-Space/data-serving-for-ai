SELECT * FROM {{ ref('stg_products') }}
UNION ALL
SELECT 'UNKNOWN', 'Không có trong danh mục', 'Không rõ', NULL, NULL, NULL, NULL, NULL

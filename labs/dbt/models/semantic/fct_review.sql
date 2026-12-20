-- Bình luận đã được AI phân loại ở Lab 3, kèm ngày viết, đưa vào mart để semantic layer dùng được.
SELECT i.review_id, i.product_id, i.rating, i.cam_xuc, i.ly_do, i.tom_tat, r.created_at::date AS created_date
FROM {{ source('shop_ai', 'review_insight') }} AS i
JOIN {{ source('shop_raw', 'reviews') }} AS r ON r.review_id = i.review_id
WHERE i.error IS NULL

-- Độ chính xác so với đáp án. Đáp án chỉ có lý do: hai_long là tích cực, còn lại là tiêu cực.
SELECT
  count(*) AS da_cham,
  round(100.0 * count(*) FILTER (WHERE i.ly_do = t.ly_do) / count(*), 1) AS ly_do_dung_pct,
  round(100.0 * count(*) FILTER (WHERE i.cam_xuc = CASE WHEN t.ly_do = 'hai_long' THEN 'tich_cuc' ELSE 'tieu_cuc' END) / count(*), 1) AS cam_xuc_dung_pct
FROM shop_ai.review_insight AS i
JOIN shop_ai.review_truth AS t ON t.review_id = i.review_id
WHERE i.error IS NULL;

-- Sai ở đâu
SELECT t.ly_do AS dap_an, i.ly_do AS ai_tra_loi, count(*) AS so_review, min(i.review_text) AS vi_du
FROM shop_ai.review_insight AS i
JOIN shop_ai.review_truth AS t ON t.review_id = i.review_id
WHERE i.ly_do != t.ly_do
GROUP BY dap_an, ai_tra_loi
ORDER BY so_review DESC;

-- Số sao cao nhưng lời bình phàn nàn
SELECT review_id, product_id, rating, tom_tat, review_text
FROM shop_ai.review_insight
WHERE rating >= 4 AND cam_xuc = 'tieu_cuc'
ORDER BY review_id;

-- Lý do bị chê theo nhà cung cấp và danh mục
SELECT p.supplier_id, p.category, i.ly_do, count(*) AS so_review
FROM shop_ai.review_insight AS i
JOIN shop_mart.dim_product AS p ON p.product_id = i.product_id
WHERE i.cam_xuc = 'tieu_cuc'
GROUP BY p.supplier_id, p.category, i.ly_do
ORDER BY so_review DESC
LIMIT 10;

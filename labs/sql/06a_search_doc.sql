-- Lab 6, bước 1: bảng văn bản để tìm sản phẩm. Warehouse chỉ giữ văn bản, không giữ vector.
-- processing_time: thời điểm dòng được thêm hoặc sửa. Job đồng bộ hằng ngày lấy các dòng của ngày T-1.
DROP TABLE IF EXISTS shop_ai.product_search_doc;
CREATE TABLE shop_ai.product_search_doc AS
SELECT
  p.product_id,
  p.product_name,
  p.category,
  p.description,
  COALESCE(a.dip_dung, 'hang_ngay') AS dip_dung,
  CASE COALESCE(a.dip_dung, 'hang_ngay')
    WHEN 'giu_am' THEN 'giữ ấm, trời lạnh' WHEN 'di_bien' THEN 'đi biển, du lịch hè' WHEN 'tiec' THEN 'dự tiệc, sự kiện'
    WHEN 'cong_so' THEN 'công sở, đi làm' WHEN 'o_nha' THEN 'mặc ở nhà, đi ngủ' WHEN 'the_thao' THEN 'tập thể thao, gym'
    ELSE 'mặc hằng ngày' END AS hoan_canh_mac,
  now() AS processing_time
FROM shop_stg.stg_products AS p
LEFT JOIN shop_ai.product_attribute AS a ON a.product_id = p.product_id;

-- Phải ra 120 sản phẩm, 0 dòng thiếu mô tả.
SELECT count(*) AS san_pham, count(*) FILTER (WHERE description IS NULL OR description = '') AS thieu_mo_ta
FROM shop_ai.product_search_doc;

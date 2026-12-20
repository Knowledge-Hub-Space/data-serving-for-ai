-- Mỗi bình luận thành một dòng có cấu trúc.
CREATE TABLE IF NOT EXISTS shop_ai.review_insight (
  review_id text PRIMARY KEY,
  product_id text,
  rating int,
  review_text text,
  cam_xuc text,
  ly_do text,
  tom_tat text,
  error text,
  processed_at timestamptz
);
COMMENT ON COLUMN shop_ai.review_insight.product_id IS 'Mã sản phẩm, nối với shop_mart.dim_product';
COMMENT ON COLUMN shop_ai.review_insight.rating IS 'Số sao khách chấm, 1 tới 5';
COMMENT ON COLUMN shop_ai.review_insight.review_text IS 'Bình luận gốc';
COMMENT ON COLUMN shop_ai.review_insight.cam_xuc IS 'tich_cuc, tieu_cuc hoặc trung_tinh, do AI đọc từ bình luận';
COMMENT ON COLUMN shop_ai.review_insight.ly_do IS 'Lý do chính: chat_size, ra_mau, giao_hang, chat_luong, hai_long. Do AI đọc';
COMMENT ON COLUMN shop_ai.review_insight.tom_tat IS 'Tóm tắt tối đa 10 từ, do AI viết';

-- Bước 1: chốt danh sách review CHƯA xử lý, hoặc lần trước lỗi, ra bảng riêng. LIMIT 20 để thử prompt.
-- Prompt ổn rồi thì đổi thành LIMIT 100 và chạy lặp cả file tới khi review_todo còn 0 dòng.
-- Mỗi lượt ghi kết quả ngay, nên một lượt hỏng chỉ mất tối đa 100 lời gọi.
DROP TABLE IF EXISTS shop_ai.review_todo;
CREATE TABLE shop_ai.review_todo AS
SELECT r.review_id, r.product_id, r.rating, r.review_text
FROM shop_raw.reviews AS r
LEFT JOIN shop_ai.review_insight AS d ON d.review_id = r.review_id AND d.error IS NULL
WHERE d.review_id IS NULL
ORDER BY r.review_id
LIMIT 20;

-- Bước 2: gọi Gemini trên đúng bảng đó. Không đưa số sao vào prompt, để so được sao với lời bình.
DROP TABLE IF EXISTS shop_ai.review_result;
CREATE TABLE shop_ai.review_result AS
SELECT
  t.*,
  shop_ai.generate(
    'Đọc bình luận của khách mua quần áo (có thể gõ không dấu). '
    || 'cam_xuc: tich_cuc nếu khen, tieu_cuc nếu phàn nàn, trung_tinh nếu không rõ. '
    || 'ly_do, chọn một: chat_size (chật, nhỏ, sai bảng size), ra_mau (phai hoặc lem màu), '
    || 'giao_hang (giao chậm, giao nhầm, hộp hỏng), chat_luong (rách, bung chỉ, vải kém), '
    || 'hai_long (không phàn nàn). Bình luận: ' || t.review_text,
    '{"type": "object",
      "properties": {
        "cam_xuc": {"type": "string", "enum": ["tich_cuc", "tieu_cuc", "trung_tinh"]},
        "ly_do": {"type": "string", "enum": ["chat_size", "ra_mau", "giao_hang", "chat_luong", "hai_long"]},
        "tom_tat": {"type": "string", "description": "tóm tắt tối đa 10 từ, tiếng Việt có dấu"}
      },
      "required": ["cam_xuc", "ly_do", "tom_tat"]}'
  ) AS ai
FROM shop_ai.review_todo AS t;

-- Bước 3: ghi vào bảng kết quả. Dòng lỗi được giữ lại lý do, lần sau tự chạy lại.
MERGE INTO shop_ai.review_insight AS t
USING (
  SELECT review_id, product_id, rating, review_text,
         ai ->> 'cam_xuc' AS cam_xuc, ai ->> 'ly_do' AS ly_do, ai ->> 'tom_tat' AS tom_tat, ai ->> 'error' AS error
  FROM shop_ai.review_result
) AS s
ON t.review_id = s.review_id
WHEN MATCHED THEN UPDATE SET cam_xuc = s.cam_xuc, ly_do = s.ly_do, tom_tat = s.tom_tat, error = s.error, processed_at = now()
WHEN NOT MATCHED THEN INSERT (review_id, product_id, rating, review_text, cam_xuc, ly_do, tom_tat, error, processed_at)
  VALUES (s.review_id, s.product_id, s.rating, s.review_text, s.cam_xuc, s.ly_do, s.tom_tat, s.error, now());

-- AI đọc đúng bao nhiêu phần trăm số dòng hàng trên phiếu
SELECT
  count(*) AS so_dong,
  round(100.0 * count(*) FILTER (WHERE r.quantity = t.quantity AND r.unit_cost = t.unit_cost) / count(*), 1) AS doc_dung_pct
FROM shop_ai.receipt_truth AS t
LEFT JOIN shop_ai.goods_receipt_line AS r
  ON r.receipt_id = t.receipt_id AND r.product_id = t.product_id AND r.size = t.size;

-- Phiếu có tổng tiền in trên giấy khác tổng các dòng: cần người xem lại
SELECT receipt_id, min(supplier_id) AS supplier_id, max(printed_total) AS tong_in_tren_phieu,
       sum(quantity * unit_cost) AS tong_cac_dong
FROM shop_ai.goods_receipt_line
GROUP BY receipt_id
HAVING max(printed_total) != sum(quantity * unit_cost);

-- Giá vốn còn thiếu trong danh mục, lấy được từ phiếu nhập
SELECT p.product_id, p.product_name, max(r.unit_cost) AS gia_von_tu_phieu
FROM shop_stg.stg_products AS p
JOIN shop_ai.goods_receipt_line AS r ON r.product_id = p.product_id
WHERE p.cost_price IS NULL
GROUP BY p.product_id, p.product_name;

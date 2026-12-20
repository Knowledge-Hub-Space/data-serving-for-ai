-- Lab 7: các view graph nằm trong dbt (dbt/models/graph), dựng bằng:
--   cd dbt && dbt build --profiles-dir . --select graph
-- dbt tạo lại view staging và bảng mart mỗi lần build. View tạo bằng SQL tay phụ thuộc vào chúng sẽ bị xoá theo,
-- nên view graph phải do dbt quản lý.

-- Kiểm tra: 600 khách, 120 sản phẩm, 8 nhà cung cấp, 3.135 cạnh BOUGHT, 120 cạnh SUPPLIES.
SELECT
  (SELECT count(*) FROM shop_graph.customer) AS khach,
  (SELECT count(*) FROM shop_graph.product) AS san_pham,
  (SELECT count(*) FROM shop_graph.supplier) AS nha_cung_cap,
  (SELECT count(*) FROM shop_graph.bought) AS canh_bought,
  (SELECT count(*) FROM shop_graph.supplies) AS canh_supplies;

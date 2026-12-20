# Runbook vận hành Data Platform của shop

## Hệ thống

| Thành phần | Vai trò |
|---|---|
| Ceph, bucket `shop` | File nguồn: `raw/<bảng>/dt=YYYY-MM-DD/`, ảnh `receipts/`, kết quả AI `ai/`, văn bản tìm kiếm `search_docs/` |
| PostgreSQL, database `shop` | Warehouse. `shop_raw` (nạp từ Ceph), `shop_stg` (view dbt), `shop_mart` (bảng dbt), `shop_ai` (kết quả AI), `shop_graph` (view cho Neo4j) |
| dbt | Biến đổi raw → staging → mart, code trong repo Gitea `shop-data-platform`, thư mục `dbt/` |
| Airflow | DAG `shop_pipeline` (6:00 hằng ngày: load_raw → dbt_build → sync_graph), DAG `shop_reports` (báo cáo, chạy tay) |
| OpenMetadata | Catalog: mô tả bảng, cột, lineage giữa các bảng và DAG |
| Gitea | Code của dbt, SQL, DAG, agent |

## Quy trình khi một job lỗi

1. Lấy lần chạy lỗi gần nhất và dòng lỗi trong log Airflow.
2. Đọc file DAG trong `airflow/dags/` của Gitea để biết task chạy file nào: tham số `op_args` hoặc lệnh `bash_command`. Rồi đọc file đó, tìm đúng đoạn code gây lỗi.
3. Đối chiếu với schema thật trong PostgreSQL: cột có tồn tại không, kiểu dữ liệu là gì. Khi lỗi liên quan tới giá trị, chạy một câu SELECT nhỏ để xem mẫu dữ liệu.
4. Xem lineage trong OpenMetadata để biết bảng nào phía sau bị ảnh hưởng.
5. Đề xuất bản sửa SQL, chạy dry run (EXPLAIN) để chắc câu SQL hợp lệ. Không tự sửa code và không chạy lệnh ghi.
6. Dry run không đọc dữ liệu, nên không bắt được lỗi do giá trị. Khi lỗi gốc là lỗi giá trị, chạy phần SELECT của bản sửa bằng `run_select` trên toàn bộ bảng, ví dụ bọc trong `SELECT count(*) FROM (...)`. Chỉ đề xuất bản sửa đã chạy qua bước này.

## Quy trình khi hỏi một bảng được tạo thế nào

1. Tìm bảng trong OpenMetadata để lấy mô tả và lineage phía trước (upstream).
2. Bảng do dbt tạo thì code nằm ở `dbt/models/<tầng>/<tên model>.sql` trong Gitea. Tầng là `staging`, `marts`, `graph` hoặc `semantic`. Tên model của view graph có tiền tố `graph_`, ví dụ view `shop_graph.bought` là `dbt/models/graph/graph_bought.sql`.
3. Đọc file đó. Nêu bảng nguồn theo các `ref()` và `source()` trong code, và công thức của cột được hỏi đúng như code viết.
4. So bảng nguồn trong code với lineage của OpenMetadata. Hai nguồn khác nhau thì nêu ra, không chọn một bên.

## Quy trình khi hỏi một bảng có còn dùng không

1. Xem số lần đọc (seq_scan, idx_scan) và lần đọc gần nhất (last_seq_scan) trong thống kê PostgreSQL.
2. Xem downstream trong lineage của OpenMetadata, và tìm tên bảng trong code Gitea.
3. Bảng không có downstream, không có code tham chiếu và không có lượt đọc gần đây là ứng viên để dọn. Chỉ đề xuất, không xoá.

## Ứng dụng nào đọc bảng nào

Lineage của OpenMetadata dừng ở bảng. Các ứng dụng đọc dữ liệu thì ghi ở đây.

| Ứng dụng | Đọc | Qua |
|---|---|---|
| Agent `shop_analyst` (Lab 9) | `shop_mart.fct_order_item`, `shop_mart.dim_product`, `shop_mart.fct_review` | MetricFlow, role `shop_analyst` |
| Agent `shop_analyst`, tool mua kèm | Graph trong Neo4j | Cypher |
| Agent `shop_assistant` (Lab 10) | `shop_mart.dim_product`, `shop_raw.inventory` | SQL có tham số |
| Agent `shop_assistant` | Collection `products` trong Qdrant, dựng từ `shop_ai.product_search_doc` | Qdrant API |
| Agent `shop_assistant`, tool mua kèm | Graph trong Neo4j | Cypher |
| Task `sync_graph` của DAG `shop_pipeline` | Các view trong `shop_graph` | Ghi sang Neo4j |
| Graph trong Neo4j | Dựng từ các view `shop_graph`, đọc từ `shop_mart.fct_order_item`, `dim_customer`, `dim_product` | |

## Quy ước dữ liệu đã biết

- `shop_raw.orders.order_ts` có hai định dạng: `YYYY-MM-DD HH24:MI:SS` và `DD/MM/YYYY HH24:MI`. `shop_stg.stg_orders.order_ts` đã chuẩn hoá về timestamp.
- Doanh thu là `net_revenue` trong `shop_mart.fct_order_item`. Không có cột `revenue`.
- Không đưa tên, email, số điện thoại của khách vào câu trả lời.

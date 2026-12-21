# Data Serving cho AI

Repo trả lời một câu hỏi: Data Platform phục vụ dữ liệu cho AI như thế nào. Phần giới thiệu là lý thuyết: vì sao hệ thống dữ liệu cần AI, hệ thống đó gồm những gì từ nguồn tới vận hành, team DE và team AI làm gì trong đó. Phần lab dựng lại toàn bộ hệ thống bằng công cụ open source, chạy trên một máy bằng `docker compose`.

Đọc trên web: <https://knowledge-hub-space.github.io/data-serving-for-ai/>

| Muốn | Dùng | Cần cài |
|---|---|---|
| Hiểu DE và AI đứng ở đâu trong một hệ thống dữ liệu | [Sổ Dữ liệu cho AI](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/notebook/dp-for-ai/) | Không cần gì |
| Xem bộ lab gồm những gì | [Tổng quan bộ lab](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/tong-quan/) | Không cần gì |
| Làm lab | [Lab 0](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/lab-00/) | Docker, khóa Gemini API |
| Mở site trên máy, hoặc sửa nội dung | [`make web`](#1-bắt-đầu) | Node 22+ |

## 1. Bắt đầu

Chỉ đọc thì mở <https://knowledge-hub-space.github.io/data-serving-for-ai/>. Làm lab hoặc sửa nội dung thì tải repo về:

```bash
git clone git@github.com:Knowledge-Hub-Space/data-serving-for-ai.git
cd data-serving-for-ai
make web
```

Mở <http://localhost:4310/>. Lần đầu, `make web` tự cài các gói cần thiết nên mất vài phút. Dừng bằng `Ctrl+C`.

Site dựng bằng [Docframes](https://github.com/luuduccanh34/docframes). Nếu chưa có, lệnh cài tải repo đó vào thư mục `docframes` nằm cạnh repo này. `make help` liệt kê mọi lệnh.

## 2. Đọc trên web

| Phần | Trả lời câu hỏi |
|---|---|
| [Dữ liệu cho AI](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/notebook/dp-for-ai/) | Vì sao hệ thống dữ liệu cần AI, hệ thống đó gồm ba khối nào, team DE và team AI làm gì ở từng khối |
| [Tổng quan bộ lab](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/tong-quan/) | Bốn hình dạng dữ liệu, ba vai của AI, môi trường và lộ trình của bộ lab |
| [Dữ liệu](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/du-lieu/) | Các bảng nguồn, khoá nối, lỗi dữ liệu cài sẵn |

## 3. Làm lab

Bộ lab dựng một Data Platform cho bán lẻ thời trang đa kênh, rồi đưa AI vào từng bài toán. Làm theo thứ tự từ Lab 0.

| Lab | Bài |
|---|---|
| [0](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/lab-00/) | [Setup] Chuẩn bị môi trường lab |
| [1](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/lab-01/) | [Ingestion] Nạp file từ Ceph vào PostgreSQL |
| [2](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/lab-02/) | [Transform] Làm sạch và dựng mô hình sao bằng dbt |
| [Câu hỏi kinh doanh](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/bai-toan/) | [Business] Câu hỏi kinh doanh và thiết kế giải pháp |
| [3](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/lab-03/) | [AI Processor] Hàm AI trong SQL: bình luận thành bảng |
| [4](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/lab-04/) | [AI Processor] Trích thuộc tính sản phẩm bằng notebook |
| [5](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/lab-05/) | [AI Processor] Đọc ảnh phiếu nhập kho |
| [6](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/lab-06/) | [Serving] Đồng bộ văn bản sang Qdrant để tìm theo nghĩa |
| [7](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/lab-07/) | [Serving] Đồng bộ graph sang Neo4j |
| [8](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/lab-08/) | [Serving] Semantic layer bằng dbt MetricFlow |
| [8b](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/lab-08b/) | [Serving] Feature store cho model ML |
| [9](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/lab-09/) | [AI Consumer] Agent hỏi số liệu qua semantic layer |
| [10](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/lab-10/) | [AI Consumer] Trợ lý mua sắm dùng vector, graph và bảng |
| [11](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/lab-11/) | [AI Operator] Agent vận hành đọc metadata |
| [12](https://knowledge-hub-space.github.io/data-serving-for-ai/vi/labs/lab-12/) | [Teardown] Dọn dẹp |

Mọi lệnh chạy từ thư mục `labs`. Trước Lab 0, chép `labs/.env.example` thành `labs/.env` rồi điền khóa Gemini API tạo ở Google AI Studio. File `.env` nằm trong `.gitignore`.

| Hạng mục | Mức đã chạy thử |
|---|---|
| Docker | Docker Desktop, cấp 8 GB RAM và 8 CPU cho máy ảo |
| Đĩa cho image | Khoảng 7,2 GB cho năm dịch vụ chính, thêm khoảng 13,7 GB cho nhóm `ops` ở Lab 11 |
| Công cụ trên máy | `curl` và `jq`, dùng ở Lab 9 |

## 4. Cấu trúc repo

| Thư mục | Nội dung |
|---|---|
| `site/` | Site Docframes: sổ giới thiệu, trang lab |
| `labs/` | `compose.yaml`, dữ liệu, SQL, dbt, notebook, repo Feast, agent, DAG Airflow và script của bộ lab |

## 5. Deploy

Khi thay đổi trong `site/` vào nhánh `main`, GitHub Actions tự dựng lại và đưa lên <https://knowledge-hub-space.github.io/data-serving-for-ai/> ([pages.yml](.github/workflows/pages.yml)). Xem trước bản tĩnh: tắt `make web`, chạy `make site-build SITE_BASE=/data-serving-for-ai`, kết quả ở `site/out/`.

Trước khi đẩy, chạy `make site-check`. Workflow clone Docframes từ GitHub, nên mọi thay đổi Docframes mà site cần phải có trên GitHub trước.

Lần đầu cần bật một lần trên GitHub: Settings, Pages, Source chọn GitHub Actions.

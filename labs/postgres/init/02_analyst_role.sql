-- Role chỉ đọc cho agent hỏi số liệu (Lab 8, Lab 9). dbt cấp quyền SELECT trên đúng các bảng semantic layer dùng.
CREATE ROLE shop_analyst LOGIN PASSWORD 'analyst';

-- Role chỉ đọc cho agent vận hành (Lab 11): đọc được mọi bảng và thống kê sử dụng, không ghi được gì.
CREATE ROLE shop_ops LOGIN PASSWORD 'ops' IN ROLE pg_read_all_data, pg_read_all_stats;

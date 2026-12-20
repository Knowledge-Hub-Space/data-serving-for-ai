-- Lab 8: kiểm tra quyền của role chỉ đọc mà agent hỏi số liệu dùng.
-- Role shop_analyst được tạo lúc khởi tạo PostgreSQL (postgres/init/02_analyst_role.sql).
-- dbt cấp SELECT trên đúng các bảng semantic layer dùng, khai báo bằng grants trong marts.yml và dbt_project.yml.
-- Không có dim_customer, vì bảng này có tên và email. Lời dặn trong instruction có thể bị vượt qua, quyền thì không.
SELECT table_schema, table_name, privilege_type
FROM information_schema.role_table_grants
WHERE grantee = 'shop_analyst'
ORDER BY table_name;

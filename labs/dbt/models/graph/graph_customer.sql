-- Đỉnh Customer: không đưa tên và email vào graph.
SELECT customer_id, city, acquisition_source FROM {{ ref('dim_customer') }}

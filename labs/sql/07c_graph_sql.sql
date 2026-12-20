-- Câu 1 của Lab 7, viết bằng SQL trên PostgreSQL để so sánh: phải tự JOIN bảng cạnh với chính nó.
SELECT o.product_id, p.product_name, p.category, count(*) AS so_khach
FROM shop_graph.bought AS x
JOIN shop_graph.bought AS o ON o.customer_id = x.customer_id AND o.product_id != x.product_id
JOIN shop_graph.product AS p ON p.product_id = o.product_id
WHERE x.product_id = 'P097'
GROUP BY 1, 2, 3
ORDER BY so_khach DESC, o.product_id
LIMIT 5;

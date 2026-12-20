// Lab 7: hỏi graph. Chạy từng câu trong Neo4j Browser, http://localhost:7474

// Câu 1. Khách mua áo phao P097 còn mua gì? (2 bước: sản phẩm ← khách → sản phẩm khác)
MATCH (p:Product {product_id: 'P097'})<-[:BOUGHT]-(c:Customer)-[:BOUGHT]->(other:Product)
WHERE other.product_id <> p.product_id
RETURN other.product_id, other.product_name, other.category, count(*) AS so_khach
ORDER BY so_khach DESC, other.product_id
LIMIT 5;

// Câu 2. Khách từng trả hàng của NCC04 đang mua của nhà cung cấp nào khác? (4 bước)
MATCH (s:Supplier {supplier_id: 'NCC04'})-[:SUPPLIES]->(:Product)<-[:BOUGHT {da_tra: true}]-(c:Customer)
      -[:BOUGHT]->(:Product)<-[:SUPPLIES]-(s2:Supplier)
WHERE s2.supplier_id <> s.supplier_id
RETURN s2.supplier_id, count(DISTINCT c.customer_id) AS so_khach
ORDER BY so_khach DESC, s2.supplier_id;

// Câu 3. Vẽ đường đi của câu 1 cho 10 khách. Trả về path để Neo4j Browser vẽ graph.
MATCH path = (p:Product {product_id: 'P097'})<-[:BOUGHT]-(:Customer)-[:BOUGHT]->(:Product)
RETURN path
LIMIT 10;

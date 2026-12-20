"""Trợ lý mua sắm (Lab 10): một agent dùng ba dạng dữ liệu của Data Platform.
- Vector (Lab 6): tìm sản phẩm theo nghĩa trong Qdrant.
- Graph (Lab 7): khách mua món này còn mua gì, trong Neo4j.
- Bảng (Lab 2): giá và tồn kho ở PostgreSQL."""
import os

import psycopg
from google import genai
from google.adk.agents import Agent
from google.genai import types
from neo4j import GraphDatabase
from qdrant_client import QdrantClient

qdrant = QdrantClient(url=os.environ["QDRANT_URL"])
neo = GraphDatabase.driver(os.environ["NEO4J_URI"], auth=(os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"]))
gemini = genai.Client()

# Qdrant luôn trả về các điểm gần nhất, kể cả khi shop không bán thứ khách hỏi. Điểm cosine dưới ngưỡng thì bỏ.
# Đo với gemini-embedding-001 và mẫu văn bản của Lab 6: câu liên quan từ 0,71 trở lên, câu không liên quan
# ("giày leo núi", "nồi cơm điện"...) cao nhất 0,66. Đổi model embedding hoặc mẫu văn bản thì đo lại.
MIN_SCORE = 0.68


def search_products(need: str, max_price: int = 100_000_000) -> dict:
    """Tìm sản phẩm hợp với nhu cầu của khách, chỉ lấy hàng còn trong kho.

    Args:
        need: nhu cầu bằng lời thường, ví dụ "áo ấm đi Đà Lạt".
        max_price: giá cao nhất khách chấp nhận, đơn vị đồng.
    """
    # Bước 1: tạo vector cho lời khách bằng đúng model đã dùng cho sản phẩm ở Lab 6, rồi tìm trong Qdrant.
    vector = gemini.models.embed_content(
        model="gemini-embedding-001", contents=[need],
        config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY", output_dimensionality=3072)).embeddings[0].values
    hits = qdrant.query_points("products", query=vector, limit=30, score_threshold=MIN_SCORE,
                               with_payload=["product_id"]).points
    # Giữ đúng thứ tự Qdrant trả về: phần tử đầu là gần nghĩa nhất.
    rank = {h.payload["product_id"]: i for i, h in enumerate(hits)}
    if not rank:
        return {"products": []}
    # Bước 2: giá và tồn kho đổi thường xuyên nên không nằm trong vector database, tra ở PostgreSQL.
    with psycopg.connect() as pg:
        cur = pg.execute("""
            SELECT p.product_id, p.product_name, p.list_price, array_agg(i.size ORDER BY i.size) AS sizes_in_stock
            FROM shop_mart.dim_product AS p
            JOIN shop_raw.inventory AS i ON i.product_id = p.product_id AND i.on_hand > 0
            WHERE p.product_id = ANY(%s) AND p.list_price <= %s
            GROUP BY 1, 2, 3""", (list(rank), max_price))  # tham số hoá: lời khách không ghép thẳng vào SQL
        rows = [dict(zip([c.name for c in cur.description], r)) for r in cur.fetchall()]
    rows.sort(key=lambda r: rank[r["product_id"]])
    return {"products": rows[:5]}


def bought_together(product_id: str) -> dict:
    """Tìm các sản phẩm mà khách đã mua món này cũng hay mua, kèm số khách. Dùng khi khách hỏi nên mua kèm gì.

    Args:
        product_id: mã sản phẩm, ví dụ P097, lấy từ kết quả search_products.
    """
    # Câu hỏi hai bước trên graph của Lab 7: sản phẩm <- khách -> sản phẩm khác.
    records = neo.execute_query("""
        MATCH (p:Product {product_id: $pid})<-[:BOUGHT]-(:Customer)-[:BOUGHT]->(other:Product)
        WHERE other.product_id <> p.product_id
        RETURN other.product_id AS product_id, other.product_name AS product_name,
               other.list_price AS list_price, count(*) AS so_khach
        ORDER BY so_khach DESC, product_id
        LIMIT 5""", pid=product_id).records  # tham số $pid, không ghép chuỗi
    return {"bought_together": [r.data() for r in records]}


root_agent = Agent(
    name="shop_assistant",
    # Model đặt trong compose.yaml (GEMINI_MODEL), hoặc riêng cho agent bằng AGENT_MODEL trong labs/.env.
    model=os.environ.get("AGENT_MODEL") or os.environ["GEMINI_MODEL"],
    description="Trợ lý mua sắm: tìm sản phẩm theo nhu cầu và gợi ý mua kèm.",
    instruction="""Bạn là trợ lý mua sắm của một shop thời trang. Nói tiếng Việt, thân thiện, tối đa 5 câu.
- Khách cần tìm đồ: gọi search_products. Chỉ giới thiệu sản phẩm có trong kết quả, nêu đúng tên, giá và size còn hàng.
- Size còn hàng nêu riêng cho từng món, chép đúng cột sizes_in_stock của món đó. Không gộp size của nhiều món thành một câu.
- Khách hỏi nên mua kèm gì với một món: gọi bought_together với mã của món đó, nói rõ là "khách mua món này cũng mua".
- search_products trả về danh sách rỗng nghĩa là shop không bán loại hàng đó: nói là shop chưa có, không gợi ý món khác.""",
    tools=[search_products, bought_together],
)

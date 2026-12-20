"""Kiểm tra từng thành phần của stack lab. Chỉ đọc, không tạo gì.

Chạy:  docker compose exec jupyter python scripts/check_env.py
"""
import os

checks = []


def check(name):
    def wrap(fn):
        checks.append((name, fn))
        return fn
    return wrap


@check("Ceph (S3 API)")
def _():
    import boto3
    s3 = boto3.client("s3", endpoint_url=os.environ["S3_ENDPOINT"],
                      aws_access_key_id=os.environ["S3_ACCESS_KEY"],
                      aws_secret_access_key=os.environ["S3_SECRET_KEY"], region_name="us-east-1")
    return f"{len(s3.list_buckets()['Buckets'])} bucket"


@check("PostgreSQL")
def _():
    import psycopg
    with psycopg.connect() as conn:
        version = conn.execute("SHOW server_version").fetchone()[0]
        plpy = conn.execute("SELECT count(*) FROM pg_available_extensions WHERE name = 'plpython3u'").fetchone()[0]
    return f"phiên bản {version}, PL/Python {'có' if plpy else 'KHÔNG có'}"


@check("Qdrant")
def _():
    from qdrant_client import QdrantClient
    return f"{len(QdrantClient(url=os.environ['QDRANT_URL']).get_collections().collections)} collection"


@check("Neo4j")
def _():
    from neo4j import GraphDatabase
    with GraphDatabase.driver(os.environ["NEO4J_URI"], auth=(os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"])) as d:
        return f"{d.execute_query('MATCH (n) RETURN count(n) AS n').records[0]['n']} node"


@check("Gemini API")
def _():
    if not os.environ.get("GEMINI_API_KEY"):
        raise RuntimeError("chưa có GEMINI_API_KEY trong labs/.env")
    from google import genai
    client = genai.Client()   # giữ client trong biến: client tạm bị dọn trước khi request gửi đi
    reply = client.models.generate_content(model=os.environ["GEMINI_MODEL"], contents="Trả lời đúng một chữ: OK")
    return reply.text.strip()


failed = 0
for name, fn in checks:
    try:
        print(f"OK    {name}: {fn()}")
    except Exception as e:
        failed += 1
        print(f"LỖI   {name}: {e}")
print("Tất cả OK" if not failed else f"{failed} thành phần lỗi")

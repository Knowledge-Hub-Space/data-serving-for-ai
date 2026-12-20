"""Agent hỏi số liệu (Lab 8, Lab 9): AI consumer dùng semantic layer.

Agent không viết SQL. Nó chỉ chọn metric, dimension và bộ lọc. MetricFlow biên dịch lựa chọn đó thành SQL,
nên cùng một câu hỏi luôn ra cùng một con số. MetricFlow chạy bằng role chỉ đọc shop_analyst.
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

from google.adk.agents import Agent
from neo4j import GraphDatabase

LABS = Path(__file__).resolve().parents[2]
DBT = LABS / "dbt"
MF_ENV = {**os.environ, "DBT_TARGET": "analyst", "DBT_PROFILES_DIR": str(DBT)}  # role chỉ đọc
neo = GraphDatabase.driver(os.environ["NEO4J_URI"], auth=(os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"]))


def _mf(args: list[str]) -> dict:
    """Chạy MetricFlow, trả về bảng kết quả và câu SQL đã sinh."""
    with tempfile.NamedTemporaryFile(suffix=".csv") as out:
        run = subprocess.run(["mf", "query", *args, "--csv", out.name], cwd=DBT, env=MF_ENV,
                             capture_output=True, text=True, timeout=120)
        if run.returncode != 0:
            return {"error": (run.stdout + run.stderr)[-1500:]}
        rows = Path(out.name).read_text().strip().splitlines()
    sql = subprocess.run(["mf", "query", *args, "--explain"], cwd=DBT, env=MF_ENV,
                         capture_output=True, text=True, timeout=120).stdout
    sql = sql[sql.find("SELECT") if "SELECT" in sql else 0:].strip()
    return {"csv": rows[:50], "sql": sql}


def describe_semantic_layer() -> dict:
    """Liệt kê metric, dimension và câu truy vấn mẫu của semantic layer, kèm mô tả."""
    manifest = json.loads((DBT / "target" / "semantic_manifest.json").read_text())
    return {
        "metrics": [{"name": m["name"], "label": m.get("label"), "description": m.get("description")}
                    for m in manifest["metrics"]],
        "dimensions": [f"{sm['name']}__{d['name']}" for sm in manifest["semantic_models"] for d in sm["dimensions"]]
                      + ["metric_time (chiều thời gian chung, dùng metric_time__day, __month)"],
        "saved_queries": [{"name": q["name"], "description": q.get("description")} for q in manifest.get("saved_queries", [])],
    }


def query_metrics(metrics: list[str], group_by: list[str] = [], where: str = "",
                  order_by: list[str] = [], limit: int = 20) -> dict:
    """Tính metric qua MetricFlow. MetricFlow tự sinh SQL, tự join bảng theo relationship đã khai báo.

    Args:
        metrics: tên metric, ví dụ ["doanh_thu"].
        group_by: dimension để chia nhóm, ví dụ ["order_item__channel", "metric_time__month"].
        where: bộ lọc theo cú pháp MetricFlow, ví dụ "{{ TimeDimension('metric_time', 'month') }} = '2026-11-01'".
        order_by: sắp xếp, thêm dấu - ở đầu để giảm dần, ví dụ ["-doanh_thu"].
        limit: số dòng tối đa.
    """
    args = ["--metrics", ",".join(metrics)]
    if group_by:
        args += ["--group-by", ",".join(group_by)]
    if where:
        args += ["--where", where]
    if order_by:
        args += ["--order", ",".join(order_by)]
    return _mf(args + ["--limit", str(min(int(limit), 50))])


def run_saved_query(name: str, where: str = "") -> dict:
    """Chạy một câu truy vấn mẫu đã kiểm tra, có thể thêm bộ lọc.

    Args:
        name: tên câu truy vấn mẫu, lấy từ describe_semantic_layer.
        where: bộ lọc thêm, cú pháp như query_metrics.
    """
    return _mf(["--saved-query", name] + (["--where", where] if where else []))


def bought_together(product_id: str) -> dict:
    """Sản phẩm mà khách mua món này cũng mua, kèm số khách. Đọc từ graph ở Lab 7.

    Args:
        product_id: mã sản phẩm, ví dụ P097.
    """
    records = neo.execute_query("""
        MATCH (p:Product {product_id: $pid})<-[:BOUGHT]-(:Customer)-[:BOUGHT]->(other:Product)
        WHERE other.product_id <> p.product_id
        RETURN other.product_id AS product_id, other.product_name AS product_name, count(*) AS so_khach
        ORDER BY so_khach DESC, product_id LIMIT 5""", pid=product_id).records
    return {"bought_together": [r.data() for r in records]}


root_agent = Agent(
    name="shop_analyst",
    # Model đặt trong compose.yaml (GEMINI_MODEL), hoặc riêng cho agent bằng AGENT_MODEL trong labs/.env.
    model=os.environ.get("AGENT_MODEL") or os.environ["GEMINI_MODEL"],
    description="Trả lời câu hỏi số liệu của shop thời trang qua semantic layer.",
    instruction=(LABS / "semantic" / "instructions.md").read_text()
    + "\n\n## Từ vựng\n\n" + (LABS / "semantic" / "glossary.csv").read_text(),
    tools=[describe_semantic_layer, query_metrics, run_saved_query, bought_together],
)

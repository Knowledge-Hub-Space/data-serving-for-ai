"""Đồng bộ graph từ view shop_graph (PostgreSQL) sang Neo4j. Bản .py của notebook 07, để Airflow gọi.

Chạy tay:  python -m pipeline.sync_graph
"""
import os
from datetime import datetime, timezone

import psycopg
from neo4j import GraphDatabase

NODES = {
    "Customer": ("shop_graph.customer", "customer_id"),
    "Product": ("shop_graph.product", "product_id"),
    "Supplier": ("shop_graph.supplier", "supplier_id"),
}
EDGES = {
    "BOUGHT": ("shop_graph.bought", "Customer", "customer_id", "Product", "product_id"),
    "SUPPLIES": ("shop_graph.supplies", "Supplier", "supplier_id", "Product", "product_id"),
}


def run():
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    with psycopg.connect() as pg, GraphDatabase.driver(
            os.environ["NEO4J_URI"], auth=(os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"])) as neo:
        def read(view):
            cur = pg.execute(f"SELECT * FROM {view}")
            cols = [c.name for c in cur.description]
            return [dict(zip(cols, r)) for r in cur.fetchall()]

        for label, (view, key) in NODES.items():
            neo.execute_query(f"CREATE CONSTRAINT {label.lower()}_key IF NOT EXISTS FOR (n:{label}) REQUIRE n.{key} IS UNIQUE")
            rows = read(view)
            neo.execute_query(f"UNWIND $rows AS r MERGE (n:{label} {{{key}: r.{key}}}) SET n += r, n.sync_run = $run",
                              rows=rows, run=run_id)
            print(label, len(rows), "đỉnh")
        for rel, (view, src, sk, dst, dk) in EDGES.items():
            rows = [{"a": r.pop(sk), "b": r.pop(dk), "props": r} for r in read(view)]
            neo.execute_query(f"""UNWIND $rows AS r
                MATCH (a:{src} {{{sk}: r.a}}), (b:{dst} {{{dk}: r.b}})
                MERGE (a)-[e:{rel}]->(b) SET e += r.props, e.sync_run = $run""", rows=rows, run=run_id)
            print(rel, len(rows), "cạnh")
        e = neo.execute_query("MATCH ()-[e]->() WHERE e.sync_run <> $run DELETE e RETURN count(e) AS n", run=run_id).records[0]["n"]
        n = neo.execute_query("MATCH (n) WHERE n.sync_run <> $run DETACH DELETE n RETURN count(n) AS n", run=run_id).records[0]["n"]
        print("xoá", n, "đỉnh cũ,", e, "cạnh cũ")


if __name__ == "__main__":
    run()

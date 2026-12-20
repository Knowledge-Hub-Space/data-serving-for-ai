"""Pipeline hằng ngày của shop: nạp raw → dbt dựng staging và mart → đồng bộ graph sang Neo4j.

Mỗi task gọi lại đúng code của các lab. Airflow giữ lịch, thứ tự, lịch sử chạy và log của từng task.
"""
import os
import sys
from datetime import datetime

from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.standard.operators.python import PythonOperator
from airflow.sdk import DAG

LABS = os.environ.get("LABS", "/opt/airflow/labs")
sys.path.insert(0, LABS)


def load_raw():
    from pipeline.load_raw import TABLES, load
    for table in TABLES:
        load(table)


def sync_graph():
    from pipeline.sync_graph import run
    run()


with DAG(
    dag_id="shop_pipeline",
    description="Lab 1 → Lab 2 → Lab 7, chạy mỗi sáng",
    schedule="0 6 * * *",
    start_date=datetime(2026, 12, 1),
    catchup=False,
    max_active_runs=1,   # dbt build đổi tên bảng, hai lượt chạy song song sẽ va nhau
    tags=["shop"],
) as dag:
    t_load = PythonOperator(task_id="load_raw", python_callable=load_raw)
    t_dbt = BashOperator(
        task_id="dbt_build",
        # chỉ staging và mart; semantic layer (Lab 8) build riêng
        bash_command=f"cd {LABS}/dbt && dbt build --profiles-dir . --select staging marts graph --target-path /tmp/dbt-target --log-path /tmp/dbt-logs",
    )
    t_graph = PythonOperator(task_id="sync_graph", python_callable=sync_graph)
    t_load >> t_dbt >> t_graph

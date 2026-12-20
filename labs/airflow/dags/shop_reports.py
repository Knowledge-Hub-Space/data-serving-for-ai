"""Hai báo cáo mới viết, chạy tay. Lab 11 cố ý để cả hai lỗi, cho agent vận hành tìm nguyên nhân.

Mỗi task chạy một file SQL trong labs/sql.
"""
import os
from datetime import datetime
from pathlib import Path

import psycopg
from airflow.providers.standard.operators.python import PythonOperator
from airflow.sdk import DAG

LABS = Path(os.environ.get("LABS", "/opt/airflow/labs"))


def run_sql(file):
    sql = (LABS / "sql" / file).read_text()
    print(f"chạy {file}")
    with psycopg.connect() as conn:
        conn.execute(sql)


with DAG(
    dag_id="shop_reports",
    description="Báo cáo theo khách và theo giờ, chạy tay",
    schedule=None,
    start_date=datetime(2026, 12, 1),
    catchup=False,
    tags=["shop", "lab11"],
) as dag:
    PythonOperator(task_id="mart_customer_month", python_callable=run_sql, op_args=["11a_broken.sql"])
    PythonOperator(task_id="mart_hourly_orders", python_callable=run_sql, op_args=["11b_broken.sql"])

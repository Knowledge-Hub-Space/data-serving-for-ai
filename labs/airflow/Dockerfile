# Airflow của bộ lab: chạy pipeline shop theo lịch. Thêm thư viện để task gọi được Ceph, PostgreSQL, Neo4j và dbt.
FROM apache/airflow:3.4.1-python3.12
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

-- Database riêng cho OpenMetadata và Airflow (Lab 11). Chỉ chạy khi volume PostgreSQL còn trống.
CREATE USER openmetadata_user WITH PASSWORD 'openmetadata_password';
CREATE DATABASE openmetadata_db OWNER openmetadata_user;
CREATE USER airflow WITH PASSWORD 'airflow';
CREATE DATABASE airflow_db OWNER airflow;

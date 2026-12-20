"""Nạp file nguồn từ Ceph vào shop_raw. Bản .py của notebook 01, để Airflow gọi theo lịch.

Chạy tay:  python -m pipeline.load_raw
"""
import csv
import io
import json
import os
import re

import boto3
import psycopg

SCHEMA = "shop_raw"
TABLES = {
    "products": ("CSV", "product_id text, product_name text, category text, supplier_id text, description text, list_price bigint, cost_price bigint, launched_at date"),
    "customers": ("CSV", "customer_id text, full_name text, email text, city text, acquisition_source text, registered_at date, updated_at timestamp"),
    "orders": ("CSV", "order_id text, customer_id text, order_ts text, channel text, status text, discount_amount bigint, shipping_fee bigint, payment_method text"),
    "order_items": ("CSV", "order_id text, line_no int, product_id text, size text, quantity int, unit_price bigint"),
    "returns": ("CSV", "return_id text, order_id text, line_no int, product_id text, returned_at timestamp, reason_code text, refund_amount bigint"),
    "inventory": ("CSV", "snapshot_date date, product_id text, size text, on_hand int"),
    "reviews": ("JSON", "review_id text, product_id text, order_id text, customer_id text, rating int, review_text text, created_at timestamp"),
    "web_events": ("JSON", "event_id text, event_ts timestamptz, session_id text, customer_id text, platform text, event_type text, product_id text, search jsonb, order_id text"),
}


def _s3():
    return boto3.client("s3", endpoint_url=os.environ["S3_ENDPOINT"],
                        aws_access_key_id=os.environ["S3_ACCESS_KEY"],
                        aws_secret_access_key=os.environ["S3_SECRET_KEY"], region_name="us-east-1")


def _rows(kind, body, names):
    text = body.decode("utf-8")
    if kind == "CSV":
        reader = csv.reader(io.StringIO(text))
        next(reader)
        for row in reader:
            yield [v if v != "" else None for v in row]
    else:
        for line in text.splitlines():
            if line.strip():
                rec = json.loads(line)
                yield [json.dumps(v, ensure_ascii=False) if isinstance(v, dict) else v for v in (rec.get(n) for n in names)]


def load(table, s3=None, pg=None):
    s3, bucket = s3 or _s3(), os.environ["BUCKET"]
    kind, columns = TABLES[table]
    names = [c.split()[0] for c in columns.split(", ")]
    keys = [o["Key"] for o in s3.list_objects_v2(Bucket=bucket, Prefix=f"raw/{table}/").get("Contents", [])]
    rows = 0
    with (pg or psycopg.connect()) as conn, conn.transaction():
        conn.execute(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}")
        conn.execute(f"CREATE TABLE IF NOT EXISTS {SCHEMA}.{table} ({columns}, dt date)")
        conn.execute(f"TRUNCATE {SCHEMA}.{table}")  # giữ bảng, vì view staging của Lab 2 đọc từ nó
        with conn.cursor().copy(f"COPY {SCHEMA}.{table} ({', '.join(names)}, dt) FROM STDIN") as copy:
            for key in keys:
                dt = re.search(r"dt=(\d{4}-\d{2}-\d{2})", key).group(1)
                for row in _rows(kind, s3.get_object(Bucket=bucket, Key=key)["Body"].read(), names):
                    copy.write_row(row + [dt])
                    rows += 1
    print(f"{table}: {len(keys)} file, {rows} dòng")
    return rows


if __name__ == "__main__":
    for t in TABLES:
        load(t)

"""Nạp một file đáp án vào schema shop_ai, qua Ceph như mọi file khác.

Đáp án do người gán, chỉ dùng để chấm kết quả của AI, không đưa vào prompt.
Chạy:  docker compose exec jupyter python scripts/load_truth.py review_truth
"""
import csv
import io
import os
import sys
from pathlib import Path

import boto3
import psycopg

name = sys.argv[1]  # review_truth, product_truth, receipt_truth, search_truth
s3 = boto3.client("s3", endpoint_url=os.environ["S3_ENDPOINT"],
                  aws_access_key_id=os.environ["S3_ACCESS_KEY"],
                  aws_secret_access_key=os.environ["S3_SECRET_KEY"], region_name="us-east-1")
bucket = os.environ["BUCKET"]
key = f"truth/{name}.csv"
s3.upload_file(str(Path(__file__).resolve().parent.parent / "data" / key), bucket, key)

rows = list(csv.reader(io.StringIO(s3.get_object(Bucket=bucket, Key=key)["Body"].read().decode("utf-8"))))
header, rows = rows[0], rows[1:]
with psycopg.connect() as pg:
    pg.execute("CREATE SCHEMA IF NOT EXISTS shop_ai")
    pg.execute(f"DROP TABLE IF EXISTS shop_ai.{name}")
    # cột toàn số nguyên thì để bigint, còn lại là text
    types = ["bigint" if all(r[i].lstrip("-").isdigit() for r in rows) else "text" for i in range(len(header))]
    pg.execute(f"CREATE TABLE shop_ai.{name} ({', '.join(f'{c} {t}' for c, t in zip(header, types))})")
    with pg.cursor().copy(f"COPY shop_ai.{name} FROM STDIN") as copy:
        for row in rows:
            copy.write_row(row)
print(f"shop_ai.{name}: {len(rows)} dòng, nguồn s3://{bucket}/{key}")

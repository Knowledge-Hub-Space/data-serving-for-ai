"""Tải file nguồn lên Ceph: data/raw → s3://shop/raw/, data/receipts → s3://shop/receipts/.

Bộ lab tải tay bằng script này, thay cho tầng ingestion. Chạy lại không sao: file cùng tên bị ghi đè.
Chạy:  docker compose exec jupyter python scripts/upload.py
"""
import os
from pathlib import Path

import boto3

s3 = boto3.client("s3", endpoint_url=os.environ["S3_ENDPOINT"],
                  aws_access_key_id=os.environ["S3_ACCESS_KEY"],
                  aws_secret_access_key=os.environ["S3_SECRET_KEY"], region_name="us-east-1")
bucket = os.environ["BUCKET"]
data = Path(__file__).resolve().parent.parent / "data"

if bucket not in [b["Name"] for b in s3.list_buckets()["Buckets"]]:
    s3.create_bucket(Bucket=bucket)
    print("tạo bucket", bucket)

count = size = 0
for folder in ("raw", "receipts"):  # không tải day2: dữ liệu gửi bù, các lab chưa dùng
    for path in sorted((data / folder).rglob("*")):
        if path.is_file():
            key = path.relative_to(data).as_posix()
            s3.upload_file(str(path), bucket, key)
            count += 1
            size += path.stat().st_size
print(f"đã tải {count} file, {size / 1024:,.0f} KB lên s3://{bucket}/")

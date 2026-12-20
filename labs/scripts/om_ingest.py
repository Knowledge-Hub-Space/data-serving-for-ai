"""Chạy một workflow ingestion của OpenMetadata. Lấy token của ingestion-bot rồi gọi lệnh `metadata ingest`.

Chạy:  docker compose run --rm --entrypoint python om-ingest /labs/scripts/om_ingest.py postgres
       (postgres, dbt hoặc airflow, ứng với file metadata/ingest_<tên>.yaml)
"""
import base64
import subprocess
import sys
import tempfile
from pathlib import Path

import requests

API = "http://openmetadata:8585/api/v1"
name = sys.argv[1]

# Tài khoản admin mặc định của OpenMetadata, chỉ dùng cho máy lab.
login = requests.post(f"{API}/users/login", json={
    "email": "admin@open-metadata.org", "password": base64.b64encode(b"admin").decode()}).json()
headers = {"Authorization": f"Bearer {login['accessToken']}"}
bot_user = requests.get(f"{API}/bots/name/ingestion-bot", headers=headers).json()["botUser"]["id"]
token = requests.get(f"{API}/users/auth-mechanism/{bot_user}", headers=headers).json()["config"]["JWTToken"]

config = (Path("/labs/metadata") / f"ingest_{name}.yaml").read_text().replace("__OM_TOKEN__", token)
with tempfile.NamedTemporaryFile("w", suffix=".yaml") as f:
    f.write(config)
    f.flush()
    sys.exit(subprocess.run(["metadata", "ingest", "-c", f.name]).returncode)

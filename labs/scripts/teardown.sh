#!/usr/bin/env bash
# Lab 12: tắt toàn bộ stack và xoá dữ liệu của lab (volume Docker). Không đụng tới file trong thư mục labs.
# Chạy từ thư mục labs:  bash scripts/teardown.sh
set -euo pipefail
cd "$(dirname "$0")/.."
echo "Volume trước khi xoá:"; docker volume ls --filter label=com.docker.compose.project=dp-lab --format '  {{.Name}}'
docker compose --profile ops --profile tools down -v --remove-orphans
echo "Volume còn lại của dp-lab:"; docker volume ls --filter label=com.docker.compose.project=dp-lab --format '  {{.Name}}' | grep . || echo "  không còn"
echo "Image của lab vẫn giữ để lần sau dựng nhanh. Xoá hẳn: docker image rm dp-lab-postgres dp-lab-jupyter dp-lab-airflow"

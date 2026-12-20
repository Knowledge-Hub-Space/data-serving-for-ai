#!/usr/bin/env bash
# Lab 11: tạo tài khoản admin và repo shop-data-platform trong Gitea, rồi đẩy code của labs lên.
# Chạy từ thư mục labs:  bash scripts/gitea_setup.sh
set -euo pipefail
cd "$(dirname "$0")/.."
# Tài khoản lab, chỉ dùng trên máy này.
docker compose exec -T -u git gitea gitea admin user create --admin --username labadmin \
  --password labadmin123 --email labadmin@lab.local --must-change-password=false 2>/dev/null || echo "labadmin đã có"
curl -sf -u labadmin:labadmin123 -H 'Content-Type: application/json' http://localhost:3000/api/v1/user/repos \
  -d '{"name":"shop-data-platform","default_branch":"main","private":false}' >/dev/null || echo "repo đã có"
# Đẩy code: dbt, SQL, pipeline, DAG, agent. Không đẩy data và .env.
tmp=$(mktemp -d)
cp -R dbt sql pipeline airflow agents semantic cypher metadata "$tmp"/
rm -rf "$tmp"/dbt/target "$tmp"/dbt/logs "$tmp"/airflow/passwords.json
find "$tmp" \( -name __pycache__ -o -name .adk \) -prune -exec rm -rf {} +
git -C "$tmp" init -q -b main
git -C "$tmp" -c user.name=labadmin -c user.email=labadmin@lab.local add -A
git -C "$tmp" -c user.name=labadmin -c user.email=labadmin@lab.local commit -qm "Code của shop data platform"
git -C "$tmp" push -qf http://labadmin:labadmin123@localhost:3000/labadmin/shop-data-platform.git main
rm -rf "$tmp"
# Repo mới tạo cần vài giây để Gitea liệt kê được nội dung. Thử lại tới 10 lần.
for i in $(seq 1 10); do
  files=$(curl -s -u labadmin:labadmin123 "http://localhost:3000/api/v1/repos/labadmin/shop-data-platform/contents?ref=main" \
          | python3 -c "import json,sys; d=json.load(sys.stdin); print(' '.join(f['name'] for f in d) if isinstance(d, list) else '')")
  [ -n "$files" ] && break
  sleep 2
done
echo "repo: ${files:-trống, kiểm tra lại lệnh push ở trên}"

#!/bin/bash
# Ceph một node cho lab: 1 mon, 1 mgr, 1 osd (bluestore trên file), 1 radosgw (S3 API cổng 7480).
# Lần đầu thì khởi tạo cụm. Các lần sau chỉ bật lại daemon, dữ liệu giữ trong volume /var/lib/ceph.
# Chỉ dùng cho lab: tắt xác thực nội bộ, mỗi pool một bản sao.
set -euo pipefail

DATA=/var/lib/ceph
CONF=/etc/ceph/ceph.conf
IP=$(hostname -i | awk '{print $1}')
S3_ACCESS_KEY=${S3_ACCESS_KEY:-labaccess}
S3_SECRET_KEY=${S3_SECRET_KEY:-labsecret}

mkdir -p "$DATA"/{mon/ceph-a,mgr/ceph-a,osd/ceph-0,radosgw/ceph-rgw} /var/log/ceph /var/run/ceph

# IP của container có thể đổi sau mỗi lần tạo lại, nên ceph.conf viết lại mỗi lần chạy.
FSID=$(cat "$DATA/fsid" 2>/dev/null || uuidgen | tee "$DATA/fsid")
cat > "$CONF" <<EOF
[global]
fsid = $FSID
mon host = $IP
public network = ${IP%.*}.0/24
auth cluster required = none
auth service required = none
auth client required = none
osd pool default size = 1
osd pool default min size = 1
mon allow pool size one = true
mon warn on pool no redundancy = false
osd crush chooseleaf type = 0
mon allow pool delete = true
# Một OSD nên giữ ít PG; autoscaler sẽ nâng số PG vượt giới hạn và làm RGW treo khi tạo pool.
osd pool default pg num = 8
osd pool default pgp num = 8
osd pool default pg autoscale mode = off
mon max pg per osd = 500
mon warn on insecure global id reclaim allowed = false
mon warn on msgr2 not enabled = false
# Chỉ dùng msgr v1. Với auth none, radosgw không kết nối được qua msgr v2.
ms bind msgr2 = false

[osd]
osd objectstore = bluestore
bluestore block create = true
bluestore block size = 10737418240
osd memory target = 1073741824

[client.rgw.a]
rgw frontends = beast port=7480
EOF

if [ ! -f "$DATA/mon/ceph-a/done" ]; then
  echo "[ceph] khởi tạo cụm mới"
  monmaptool --create --clobber --addv a "[v1:$IP:6789]" --fsid "$FSID" /tmp/monmap
  ceph-mon --mkfs -i a --monmap /tmp/monmap --keyring /dev/null
  touch "$DATA/mon/ceph-a/done"
else
  # Đổi IP trong monmap cho khớp IP mới của container.
  ceph-mon -i a --extract-monmap /tmp/monmap
  monmaptool --rm a /tmp/monmap
  monmaptool --addv a "[v1:$IP:6789]" /tmp/monmap
  ceph-mon -i a --inject-monmap /tmp/monmap
fi

ceph-mon -i a
ceph-mgr -i a

if [ ! -f "$DATA/osd/ceph-0/done" ]; then
  ceph osd create >/dev/null
  ceph osd crush add osd.0 1 root=default host=lab
  ceph-osd -i 0 --mkfs
  touch "$DATA/osd/ceph-0/done"
fi
ceph-osd -i 0

radosgw -n client.rgw.a --rgw-data "$DATA/radosgw/ceph-rgw"

for i in $(seq 1 60); do
  curl -sf http://localhost:7480 >/dev/null && break
  sleep 2
done

if ! radosgw-admin user info --uid lab >/dev/null 2>&1; then
  radosgw-admin user create --uid lab --display-name "lab" \
    --access-key "$S3_ACCESS_KEY" --secret-key "$S3_SECRET_KEY" >/dev/null
fi

echo "[ceph] sẵn sàng: S3 API ở cổng 7480"
ceph -s
tail -F /var/log/ceph/*.log 2>/dev/null

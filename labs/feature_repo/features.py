"""Khai báo cho Feast: entity nào, feature nào, đọc từ bảng nào của Data Platform.

Feast không tính feature. Bảng shop_feature.customer_features do dbt dựng (models/features).
"""
from datetime import timedelta

from feast import Entity, FeatureView, Field, ValueType
from feast.infra.offline_stores.contrib.postgres_offline_store.postgres_source import PostgreSQLSource
from feast.types import Int64

customer = Entity(
    name="customer",
    join_keys=["customer_id"],
    value_type=ValueType.STRING,
    description="Khách hàng của shop",
)

customer_source = PostgreSQLSource(
    name="customer_features_source",
    query="SELECT * FROM shop_feature.customer_features",
    timestamp_field="feature_ts",  # cột thời gian: giá trị có hiệu lực từ lúc nào
)

customer_features = FeatureView(
    name="customer_features",
    entities=[customer],
    # Bảng có một dòng mỗi ngày. Quá 2 ngày không có dòng mới thì coi như không có giá trị.
    ttl=timedelta(days=2),
    schema=[
        Field(name="so_don_30_ngay", dtype=Int64),
        Field(name="chi_tieu_30_ngay", dtype=Int64),
        Field(name="so_ngay_tu_lan_mua_cuoi", dtype=Int64),
        Field(name="tong_so_don", dtype=Int64),
    ],
    online=True,
    source=customer_source,
)

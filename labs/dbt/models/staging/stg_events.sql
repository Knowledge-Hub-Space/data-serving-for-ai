SELECT
  event_id,
  event_ts,
  (event_ts AT TIME ZONE 'Asia/Ho_Chi_Minh')::date AS event_date,  -- ngày kinh doanh tính theo giờ Việt Nam
  session_id,
  customer_id,
  platform,
  event_type,
  product_id,
  search ->> 'query' AS search_query,
  (search ->> 'result_count')::int AS search_result_count,
  order_id
FROM {{ source('shop_raw', 'web_events') }}

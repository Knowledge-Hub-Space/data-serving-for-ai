{% test dbt_utils_unique_pair(model, a, b) %}
-- Mỗi cặp (a, b) chỉ xuất hiện một lần.
SELECT {{ a }}, {{ b }} FROM {{ model }} GROUP BY 1, 2 HAVING count(*) > 1
{% endtest %}

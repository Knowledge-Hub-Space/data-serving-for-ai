{# Dùng đúng tên schema khai báo (shop_stg, shop_mart), không ghép thêm tiền tố public_. #}
{% macro generate_schema_name(custom_schema_name, node) -%}
  {{ custom_schema_name if custom_schema_name else target.schema }}
{%- endmacro %}

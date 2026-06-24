-- Generic test: validates record_id follows MIDAS convention
-- Format: {COUNTRY_PREFIX}-{YEAR}-{SEQ}
-- Examples: USA-2025-001, DEU-2025-003, BRA-2025-007

{% test valid_record_id_format(model, column_name) %}

select
    {{ column_name }}
from {{ model }}
where
    {{ column_name }} is not null
    and not regexp_like({{ column_name }}, '^[A-Z]{2,3}-[0-9]{4}-[0-9]{3,}$')

{% endtest %}

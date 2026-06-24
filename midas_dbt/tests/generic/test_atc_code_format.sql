-- Generic test: validates ATC code follows WHO format
-- ATC Level 5 format: [A-Z][0-9]{2}[A-Z]{2}[0-9]{2}
-- Example: C10AA05 (Atorvastatin)

{% test valid_atc_code(model, column_name) %}

select
    {{ column_name }},
    record_id
from {{ model }}
where
    {{ column_name }} is not null
    and not regexp_like({{ column_name }}, '^[A-Z][0-9]{2}[A-Z]{2}[0-9]{2}$')

{% endtest %}

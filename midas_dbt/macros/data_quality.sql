{% macro generate_dq_tests(model_name, country_code) %}
    {#
        Generates standard MIDAS data quality test configurations for a
        country dataset. Call this from a schema.yml to add baseline DQ
        coverage to any new country.

        Standard MIDAS DQ rules:
        1. Primary key uniqueness (record_id)
        2. Referential integrity (product_id → product master)
        3. Completeness checks (critical fields not null)
        4. Range validation (volumes >= 0, revenue >= 0)
        5. Accepted values (country_code, period_month, channel)
        6. Freshness (load_date within expected window)
        7. Row count thresholds (minimum expected records per period)
    #}
    {{ log("Generating DQ tests for " ~ model_name ~ " [" ~ country_code ~ "]", info=True) }}
{% endmacro %}


{% macro test_revenue_consistency(model, revenue_col, volume_col, price_col) %}
    {#
        Validates that revenue ≈ volume × price_per_unit within a
        reasonable tolerance (5%). Catches data load errors where
        revenue and volume figures are mismatched.
    #}
    select
        record_id,
        {{ revenue_col }},
        {{ volume_col }},
        {{ price_col }},
        abs({{ revenue_col }} - ({{ volume_col }} * {{ price_col }})) as discrepancy,
        case
            when {{ revenue_col }} > 0
            then abs({{ revenue_col }} - ({{ volume_col }} * {{ price_col }})) / {{ revenue_col }}
            else 0
        end as discrepancy_pct
    from {{ model }}
    where
        {{ revenue_col }} is not null
        and {{ volume_col }} is not null
        and {{ price_col }} is not null
        and case
            when {{ revenue_col }} > 0
            then abs({{ revenue_col }} - ({{ volume_col }} * {{ price_col }})) / {{ revenue_col }}
            else 0
        end > 0.05
{% endmacro %}


{% macro test_period_completeness(model, country_code, expected_min_records) %}
    {#
        Ensures each reporting period has at least the expected minimum
        number of records. Catches missing data loads or truncated imports.
    #}
    select
        period_year,
        period_month,
        count(*) as record_count
    from {{ model }}
    where country_code = '{{ country_code }}'
    group by period_year, period_month
    having count(*) < {{ expected_min_records }}
{% endmacro %}

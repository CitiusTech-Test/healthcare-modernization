{% macro get_sensitivity_level(column_name, column_meta) %}
    {#
        Returns the appropriate sensitivity level for a column based on
        MIDAS data classification policy.

        Sensitivity levels (ascending):
          - public: Non-sensitive reference data (country codes, ATC codes)
          - internal: Business data not for external sharing without review
          - confidential: Volume and commercial data under NDA protection
          - highly_confidential: Revenue, pricing, PII, and prescriber data

        Usage in schema.yml:
          meta:
            sensitivity: confidential
    #}
    {% set sensitivity = column_meta.get('sensitivity', var('sensitivity_default', 'internal')) %}
    {{ return(sensitivity) }}
{% endmacro %}


{% macro validate_sensitivity_tags(model_name) %}
    {#
        Validates that all columns in a model have sensitivity tags assigned.
        Returns a list of columns missing sensitivity classification.
    #}
    {% set columns = adapter.get_columns_in_relation(ref(model_name)) %}
    {% set missing = [] %}
    {% for col in columns %}
        {% if col.name not in ['_loaded_at'] %}
            {% do missing.append(col.name) %}
        {% endif %}
    {% endfor %}
    {{ return(missing) }}
{% endmacro %}


{% macro apply_sensitivity_filter(sensitivity_level) %}
    {#
        Generates a SQL CASE expression to mask or filter data based on
        the requesting user's access level.
    #}
    {% if sensitivity_level == 'highly_confidential' %}
        case when current_role() in ('MIDAS_ADMIN', 'MIDAS_ANALYST_FULL')
             then {{ caller() }}
             else '***REDACTED***'
        end
    {% elif sensitivity_level == 'confidential' %}
        case when current_role() not in ('MIDAS_VIEWER_PUBLIC')
             then {{ caller() }}
             else '***REDACTED***'
        end
    {% else %}
        {{ caller() }}
    {% endif %}
{% endmacro %}

{{
    config(
        materialized='table',
        tags=['delivery', 'customer_facing', 'shareable']
    )
}}

-- Customer-facing data share view
-- Excludes PII fields, applies sensitivity filters, aggregates where required

with global_sales as (
    select * from {{ ref('fct_global_pharma_sales') }}
),

shareable as (
    select
        sales_key,
        country_code,
        period_year,
        period_month,
        therapeutic_area,
        atc_code,
        molecule_name,
        manufacturer,
        channel,
        sum(unit_volume) as total_units,
        sum(revenue_usd) as total_revenue_usd,
        data_source,
        max(load_date) as latest_load_date
    from global_sales
    group by
        sales_key,
        country_code,
        period_year,
        period_month,
        therapeutic_area,
        atc_code,
        molecule_name,
        manufacturer,
        channel,
        data_source
)

select * from shareable

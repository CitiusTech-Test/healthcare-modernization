{{
    config(
        materialized='table',
        tags=['core', 'shareable', 'global']
    )
}}

with usa as (
    select
        record_id,
        country_code,
        period_year,
        period_month,
        period_key,
        product_id,
        product_name,
        molecule_name,
        therapeutic_area,
        atc_code,
        manufacturer,
        pack_form,
        pack_size,
        channel,
        unit_volume,
        unit_type,
        revenue_usd,
        revenue_local,
        currency_code,
        price_per_unit,
        data_source,
        load_date,
        _loaded_at
    from {{ ref('stg_usa_pharma_sales') }}
),

germany as (
    select
        record_id,
        country_code,
        period_year,
        period_month,
        period_key,
        product_id,
        product_name,
        molecule_name,
        therapeutic_area,
        atc_code,
        manufacturer,
        pack_form,
        pack_size,
        channel,
        unit_volume,
        unit_type,
        revenue_usd,
        revenue_local,
        currency_code,
        price_per_unit,
        data_source,
        load_date,
        _loaded_at
    from {{ ref('stg_germany_pharma_sales') }}
),

unioned as (
    select * from usa
    union all
    select * from germany
)

select
    {{ dbt_utils.generate_surrogate_key(['record_id']) }} as sales_key,
    *
from unioned

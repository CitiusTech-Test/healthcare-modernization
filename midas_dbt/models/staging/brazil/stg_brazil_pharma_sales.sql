-- NEW COUNTRY DATASET: Brazil
-- Metadata generation pending — schema.yml not yet created.
-- This model follows the standard MIDAS staging pattern.

with source as (
    select * from {{ ref('brazil_pharma_sales') }}
),

transformed as (
    select
        record_id,
        country_code,
        period_year,
        period_month,
        {{ dbt_utils.generate_surrogate_key(['country_code', 'period_year', 'period_month']) }} as period_key,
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
        revenue_brl as revenue_usd,  -- converted in marts layer
        revenue_local,
        currency_code,
        price_per_unit,
        hospital_id,
        prescriber_crm,
        patient_segment,
        region_code,
        estado,
        data_source,
        cast(load_date as date) as load_date,
        is_validated,
        current_timestamp() as _loaded_at
    from source
    where is_validated = true
)

select * from transformed

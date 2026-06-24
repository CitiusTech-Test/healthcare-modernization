-- NEW COUNTRY DATASET: Japan
-- Metadata generation pending — schema.yml not yet created.
-- Run UC1 playbook to generate metadata following MIDAS conventions.
--
-- Japan-specific notes:
--   Channels: Yakkyoku (pharmacy), Senmon (specialty), Byouin (hospital)
--   Prescriber ID: JPDR format (Japanese Doctor Registry)
--   Segments: NHI (National Health Insurance), Jiyushinryo (free practice)
--   Geography: prefecture (todofuken)
--   Currency: JPY (Japanese Yen)

with source as (
    select * from {{ ref('japan_pharma_sales') }}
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
        revenue_jpy as revenue_usd,  -- converted in marts layer
        revenue_local,
        currency_code,
        price_per_unit,
        hospital_id,
        prescriber_id,
        patient_segment,
        region_code,
        prefecture,
        data_source,
        cast(load_date as date) as load_date,
        is_validated,
        current_timestamp() as _loaded_at
    from source
    where is_validated = true
)

select * from transformed

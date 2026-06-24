-- NEW COUNTRY DATASET: France
-- Metadata generation pending — schema.yml not yet created.
-- Run UC1 playbook to generate metadata following MIDAS conventions.
--
-- France-specific notes:
--   Channels: Officine (retail pharmacy), Retrocession (specialty), Hospitalier (hospital)
--   Prescriber ID: RPPS (Répertoire Partagé des Professionnels de Santé)
--   Segments: Securite Sociale, Mutuelle, Hospitalier
--   Geography: region_name (French administrative regions)
--   Currency: EUR
--   Regulatory: CNIL data protection requirements

with source as (
    select * from {{ ref('france_pharma_sales') }}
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
        revenue_eur as revenue_usd,  -- converted in marts layer
        revenue_local,
        currency_code,
        price_per_unit,
        hospital_id,
        prescriber_rpps,
        patient_segment,
        region_code,
        region_name,
        data_source,
        cast(load_date as date) as load_date,
        is_validated,
        current_timestamp() as _loaded_at
    from source
    where is_validated = true
)

select * from transformed

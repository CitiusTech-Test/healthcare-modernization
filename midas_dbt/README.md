# MIDAS Data Platform — DBT Project

> Pharmaceutical sales data pipeline for IQVIA's MIDAS platform, managing datasets across 90+ countries.

## Project Structure

```
midas_dbt/
├── models/
│   ├── staging/          # Country-specific staged datasets
│   │   ├── usa/          # ✅ Fully documented (schema.yml + DQ tests)
│   │   ├── germany/      # ✅ Fully documented (schema.yml + DQ tests)
│   │   └── brazil/       # ⚠️  NEW — metadata generation pending
│   └── marts/
│       ├── core/         # Global fact tables (cross-country)
│       └── delivery/     # Customer-facing share views
├── seeds/                # Sample data per country
├── macros/               # Sensitivity tags, DQ test generators
├── tests/generic/        # Reusable test definitions
├── snapshots/            # SCD Type 2 tracking
├── dbt_project.yml       # Project configuration
├── packages.yml          # DBT package dependencies
├── profiles.yml          # Snowflake connection profiles
└── METADATA_CONVENTIONS.md  # Metadata standards documentation
```

## Key Concepts

- **Sensitivity Tags**: Every column is classified as `public`, `internal`, `confidential`, or `highly_confidential`
- **Country Onboarding**: Each new country follows the pattern in `METADATA_CONVENTIONS.md`
- **Customer Data Shares**: Provisioned via configs in `onboarding/configs/`
- **Data Quality**: Baseline DQ tests are required for every staging model

## Onboarding a New Country

1. Add seed data to `seeds/<country>/`
2. Create staging model in `models/staging/<country>/`
3. Generate `schema.yml` with descriptions, sensitivity tags, and DQ tests following `METADATA_CONVENTIONS.md`
4. Add country to `fct_global_pharma_sales` union
5. Run `dbt test` to validate
6. Submit PR for review

## Devin Playbooks

Two playbooks automate the most time-consuming steps:

- **UC1 — Intelligent Metadata Inference**: Generates `schema.yml` for new country datasets
- **UC2 — Automated Onboarding Config Generation**: Generates customer provisioning configs from natural language requests

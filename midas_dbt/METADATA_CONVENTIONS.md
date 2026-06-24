# MIDAS Metadata Conventions

## Overview

This document defines the metadata standards for all MIDAS country datasets. When onboarding a new country dataset, all schema YAML files must follow these conventions to ensure consistency across 90+ country datasets.

## Sensitivity Classification

Every column must have a `sensitivity` tag in its `meta` block. The levels are:

| Level | Description | Examples |
|-------|-------------|----------|
| `public` | Non-sensitive reference data safe for any audience | country_code, atc_code, therapeutic_area |
| `internal` | Business data requiring IQVIA employment or NDA | product_id, product_name, manufacturer, channel |
| `confidential` | Commercial data under contract protection | unit_volume, hospital_id |
| `highly_confidential` | Revenue, pricing, PII, prescriber identifiers | revenue_*, price_*, prescriber_* |

### Rules
- Revenue and pricing fields are always `highly_confidential`
- Volume fields are `confidential`
- Prescriber identifiers (NPI, LANR, CRM) are `highly_confidential` with `pii: true`
- Country codes, ATC codes, and therapeutic areas are `public`
- Product names and manufacturers are `internal`

## Column Description Standards

- Use complete sentences in descriptions
- Include the data format where applicable (e.g., "Format: PRD-{NNNNN}")
- Reference the business context (e.g., "Used for cross-country molecule-level analytics")
- Note any country-specific terminology (e.g., "German terminology: Tablette = Tablet")
- Flag HIPAA/GDPR/LGPD implications for PII columns

## Required Meta Fields

Every column's `meta` block must include:
```yaml
meta:
  sensitivity: <public|internal|confidential|highly_confidential>
  data_type: <varchar|integer|decimal|date|boolean|timestamp>
  business_domain: <system|geography|time|product|distribution|sales|financial|facility|prescriber|payer>
```

Optional meta fields:
```yaml
meta:
  pii: true  # for personally identifiable information
  hipaa_category: provider_identifier  # US-specific
  gdpr_category: professional_identifier  # EU-specific
  lgpd_category: professional_identifier  # Brazil-specific
```

## Data Quality Test Standards

Every staging model must have these minimum tests:

1. **Primary key**: `unique` + `not_null` on `record_id`
2. **Country code**: `not_null` + `accepted_values` with single country code
3. **Period fields**: `not_null` on year/month, `accepted_values` 1-12 for month
4. **Product fields**: `not_null` on product_id, product_name, molecule_name, atc_code
5. **Channel**: `not_null` + `accepted_values` with country-specific channel names
6. **Volume**: `not_null` + `accepted_range` min_value 0
7. **Revenue**: `not_null` + `accepted_range` min_value 0
8. **Load date**: `not_null`
9. **Validation flag**: `not_null`

## Country-Specific Conventions

### Channel Names by Country
- **US**: Retail, Specialty, Hospital
- **DE**: Apotheke, Spezialapo, Krankenhaus
- **BR**: Farmacia, Especializada, Hospitalar
- **JP**: Yakkyoku, Senmon, Byouin
- **KR**: Yakguk, Jeonmun, Byeongwon
- **FR**: Officine, Retrocession, Hospitalier

### Patient Segment by Country
- **US**: Commercial, Institutional
- **DE**: GKV, PKV, Stationaer
- **BR**: SUS, Privado, Institucional
- **JP**: NHI, Jiyushinryo
- **KR**: NHI
- **FR**: Securite Sociale, Mutuelle, Hospitalier

### Prescriber Identifier by Country
- **US**: NPI (prescriber_npi) — HIPAA regulated
- **DE**: LANR (prescriber_id) — GDPR regulated
- **BR**: CRM (prescriber_crm) — LGPD regulated
- **JP**: JPDR (prescriber_id) — APPI regulated
- **KR**: KPDR (prescriber_id) — PIPA regulated
- **FR**: RPPS (prescriber_rpps) — CNIL/GDPR regulated

### Geographic Fields
- **US**: region_code + state_code
- **DE**: region_code + bundesland
- **BR**: region_code + estado
- **JP**: region_code + prefecture
- **KR**: region_code + province
- **FR**: region_code + region_name

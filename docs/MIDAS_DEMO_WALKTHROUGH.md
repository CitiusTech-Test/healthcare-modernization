# MIDAS + Devin: Demo Walkthrough

> **Audience:** IQVIA MIDAS engineering leadership, CitiusTech delivery team
> **Goal:** Show a working proof point for two Playbooks that eliminate 100–330 engineer-days/year of metadata and onboarding work.
> **Positioning:** This is what the first sprint produces. By week 4, it's running on every new customer request via webhook.

---

## 1. Playbook Specs

### UC1: Intelligent Metadata Inference

| Field | Value |
|-------|-------|
| **Trigger** | Engineer opens Devin session, selects UC1 playbook, provides country name and ISO code |
| **Webhook trigger (week 4)** | Fires automatically when a new directory appears in `midas_dbt/seeds/<country>/` via GitHub push event |
| **What it reads** | `METADATA_CONVENTIONS.md` (sensitivity rules, required fields, country-specific conventions) → existing `schema.yml` files for USA and Germany (as reference patterns) → new country's seed CSV + staging SQL model |
| **What it generates** | `midas_dbt/models/staging/<country>/schema.yml` |
| **Output contents** | Model-level description + meta block, column-level descriptions (business meaning, format, cross-country context), sensitivity tags on every column (`public` / `internal` / `confidential` / `highly_confidential`), PII flags with regulatory category (`hipaa_category`, `gdpr_category`, `lgpd_category`), data quality tests (uniqueness, not-null, accepted values, range validation) |
| **Delivery** | Pull request with full context, ready for engineer review |
| **CI validation** | Schema YAML syntax check, sensitivity tag compliance check (revenue → `highly_confidential`, prescriber IDs → PII flagged), all automated in GitHub Actions |
| **Time saved** | 2–4 engineer-days → ~15 minutes (Devin execution + engineer review) |

### UC2: Automated Onboarding Config Generation

| Field | Value |
|-------|-------|
| **Trigger** | Engineer opens Devin session, selects UC2 playbook, provides customer request file path |
| **Webhook trigger (week 4)** | Fires automatically when an onboarding request is submitted (via Jira ticket, Slack message, or API call) |
| **What it reads** | Customer onboarding request (natural language) → `onboarding/configs/templates/` (config structure) → existing completed configs (conventions) → `midas_dbt/models/staging/*/schema.yml` (metadata catalog cross-reference to determine shareability and sensitivity) |
| **What it generates** | `onboarding/configs/completed/<customer>.yml` |
| **Output contents** | Snowflake share definition (column-level inclusion/exclusion based on sensitivity tags), recipient profile (auth, MFA, IP restrictions), access scopes (countries, therapeutic areas, channels, date ranges), network routing (PrivateLink/private endpoints), IAM roles and policies, data quality gates, GDPR/LGPD compliance sections, audit configuration (7-year retention), pending dependency tracking |
| **Delivery** | Pull request with generated config, validated against MIDAS schema |
| **CI validation** | Config validation (required sections, PII exclusion, MFA enforcement, audit retention), sensitivity compliance |
| **Time saved** | 3–5 engineer-days → ~20 minutes (Devin execution + engineer review) |

---

## 2. Mock Scenario: End-to-End Onboarding

### The Request (Natural Language Input)

A new customer submits this request through the standard intake process:

> **From:** Sarah Chen, VP Data Strategy, Globex BioTech International
> **Contract:** CNT-2025-0089 (Enterprise tier)
>
> We need access to MIDAS pharmaceutical sales data for our competitive intelligence and market access teams.
>
> - **Countries:** United States, Germany, and Brazil
> - **Therapeutic Areas:** Oncology and Cardiovascular only
> - **Data:** Molecule-level sales volumes, market share by channel, and revenue (NDA in place)
> - **Time Period:** Rolling 24 months
> - **Channels:** All available
> - **Cloud:** AWS, us-east-1 primary, eu-central-1 for Frankfurt office
> - **Security:** AWS PrivateLink required, corporate VPN only (10.50.0.0/16, 172.20.0.0/16), MFA, no PII
> - **Snowflake Account:** GLOBEX_BIOTECH_PROD (us-east-1)
> - **Compliance:** GDPR for German data, 7-year audit retention

### What Devin Does (Autonomous Execution)

**Step 1 — Parse the request.** Extracts structured requirements: 3 countries, 2 therapeutic areas, enterprise tier, PrivateLink, dual-region, no PII.

**Step 2 — Cross-reference the metadata catalog.** Reads `staging/usa/schema.yml`, `staging/germany/schema.yml`, `staging/brazil/schema.yml`. Determines:
- US dataset: ✓ available, certified
- Germany dataset: ✓ available, certified
- Brazil dataset: ✓ available, pending certification
- Identifies which columns are `highly_confidential` (revenue, prescriber IDs) and which are `confidential` (volumes, hospital IDs)
- Confirms PII columns exist in all three datasets → must be excluded from share

**Step 3 — Generate the config.** Produces `globex_biotech_international.yml` with every section populated:

```yaml
# Key decisions Devin made automatically:

snowflake_share:
  schemas:
    - tables:
        - name: RPT_CUSTOMER_DATA_SHARE
          columns_included:
            - country_code
            - therapeutic_area
            - molecule_name
            - channel
            - total_units         # volume access — contract allows
            - total_revenue_usd   # revenue access — NDA in place
          columns_excluded:
            - prescriber_npi      # US PII — HIPAA
            - prescriber_id       # DE PII — GDPR
            - prescriber_crm      # BR PII — LGPD
            - hospital_id         # confidential facility data
          row_filter: >-
            country_code IN ('US', 'DE', 'BR')
            AND therapeutic_area IN ('Oncology', 'Cardiovascular', 'Onkologie')
          # ↑ Devin included 'Onkologie' because it read the German schema
          #   and knows DE uses German terminology for therapeutic areas

access_scopes:
  channels:
    - Retail              # US
    - Specialty           # US
    - Hospital            # US
    - Apotheke            # DE — Devin read from German schema
    - Spezialapo          # DE
    - Krankenhaus         # DE
    - Farmacia            # BR — Devin read from Brazilian schema
    - Especializada       # BR
    - Hospitalar          # BR
  # ↑ Devin cross-referenced each country's schema.yml to populate
  #   the correct channel names per market

network_routing:
  ingress:
    type: aws_privatelink     # customer required no public internet
  secondary_region:
    type: aws_privatelink     # Frankfurt office needs eu-central-1 too

gdpr_compliance:              # Devin added because DE data is in scope
  enabled: true
  cross_border_transfer:
    mechanism: standard_contractual_clauses
    destination_countries: [US]

lgpd_compliance:              # Devin added because BR data is in scope
  enabled: true
```

**Step 4 — Validate.** Runs `validate_config.py` → VALID. No errors, no warnings.

**Step 5 — Deliver.** Creates a pull request. CI runs automatically: config validation passes, sensitivity compliance passes. Engineer reviews and merges.

### The Output (Generated Config)

Full config: [`onboarding/configs/completed/globex_biotech_international.yml`](../onboarding/configs/completed/globex_biotech_international.yml) — 230 lines covering:

| Section | What's in it |
|---------|-------------|
| **Snowflake Share** | `MIDAS_SHARE_GLOBEX_BIOTECH` → 2 schemas, column-level filtering, row filters by country + therapeutic area |
| **Recipient Profile** | External, Snowflake Secure Share, MFA required, IP-restricted to 10.50.0.0/16 + 172.20.0.0/16 |
| **Access Scopes** | US + DE + BR, Oncology + Cardiovascular, rolling 24 months, all channels (9 channel names across 3 countries), revenue + volume access |
| **Network Routing** | AWS PrivateLink primary (us-east-1) + secondary (eu-central-1), custom DNS |
| **IAM** | `MIDAS_READER_GLOBEX` + `MIDAS_MONITOR_GLOBEX` roles, cross-account trust with STS ExternalId |
| **DQ Gates** | Completeness (0.95), freshness (48h), row count anomaly (20%), sensitivity compliance check |
| **GDPR** | DPA reference, SCCs for cross-border, excluded categories |
| **LGPD** | DPO notification, excluded prescriber identifiers |
| **Audit** | 7-year retention, alerts on unauthorized access / schema change / MFA bypass |
| **Pending Dependencies** | Brazil certification pending, Japan + South Korea for Q3 expansion |

---

## 3. Sprint-to-Webhook Progression

### Week 1–2: First Sprint

```
What you get:
├── Working Playbooks (UC1 + UC2) tested against real MIDAS conventions
├── Example repository with 6 country datasets
├── CI pipeline validating every Devin-generated artifact
├── Pre-generated outputs proving the pattern works
└── Engineer review workflow: Devin generates → CI validates → human approves
```

**How it runs:** Engineer opens Devin, selects a playbook, types "Generate metadata for Japan" or "Process the Acme Corp onboarding request." Devin executes autonomously, delivers a PR. Total time: ~15–20 minutes per task.

### Week 3: Integration

```
What changes:
├── Playbooks refined based on team feedback (conventions, edge cases)
├── Snowflake MCP connected → Devin queries live metadata catalog directly
├── DBT MCP connected → Devin reads pipeline state, lineage, test results
├── PrivateLink configured → Devin operates inside IQVIA's security perimeter
└── First batch run: 5 country datasets processed in parallel
```

**How it runs:** Same as week 1, but Devin now reads live Snowflake metadata instead of file-based schemas. Output quality improves because Devin sees actual data profiles, not just sample CSVs.

### Week 4: Webhook Automation

```
What changes:
├── UC1 triggers automatically on new dataset push to GitHub
├── UC2 triggers automatically on Jira ticket / Slack message / API call
├── No engineer initiates the work — Devin fires on the event
├── Engineer role shifts from "do the work" to "review the PR"
└── Fleet parallelism: 10 countries or 50 customers simultaneously
```

**How it runs:**

```
UC1 (new country dataset):
  GitHub push to midas_dbt/seeds/australia/
    → webhook fires
    → Devin session spins up in isolated microVM
    → reads conventions + reference schemas
    → generates schema.yml
    → creates PR
    → CI validates
    → engineer reviews and merges
    
UC2 (new customer onboarding):
  Jira ticket created: "Onboard PharmaCorp — US + Japan, Oncology, Azure"
    → webhook fires
    → Devin session spins up
    → parses request, cross-references metadata catalog
    → generates provisioning config
    → creates PR
    → CI validates
    → engineer reviews and merges
```

### Steady State (Month 2+)

```
├── Playbooks continuously refined as team encounters edge cases
├── New countries onboarded in hours, not days
├── New customers provisioned in minutes, not weeks
├── Engineering capacity freed for COBOL-to-Java replatforming + IQVIA.ai
└── 100–330 engineer-days/year reclaimed
```

---

## 4. What This Proves to the IQVIA Team

| Question they'll ask | Answer this demo gives |
|---------------------|----------------------|
| "Does it understand our conventions?" | Yes — sensitivity tags, country-specific terminology, regulatory categories all generated correctly from reading the conventions doc |
| "Can it handle multiple countries?" | Yes — 6 countries in the repo, each with unique channels, segments, prescriber IDs, currencies, regulatory frameworks |
| "Does it cross-reference metadata?" | Yes — UC2 reads schema.yml sensitivity tags to determine which columns can be shared, adds the correct channel names from each country's schema |
| "What about compliance?" | Auto-generates GDPR sections for EU data, LGPD for Brazil, HIPAA annotations for US, 7-year audit retention |
| "How do we trust the output?" | CI validates every artifact: schema completeness, sensitivity tag compliance, config validation. Engineer reviews before merge. |
| "Does it scale?" | Webhook-triggered, parallel execution, isolated microVMs. 10 countries or 50 customers simultaneously. |
| "What's the timeline?" | Working playbooks in sprint 1. Webhook automation by week 4. 100–330 engineer-days/year reclaimed. |

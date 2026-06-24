# Customer Onboarding Request

**Date:** 2025-06-20
**Requestor:** Sarah Chen, VP Data Strategy, Globex BioTech
**Contract Reference:** CNT-2025-0089

---

## Customer Information

**Company:** Globex BioTech International
**Customer Tier:** Enterprise
**Primary Contact:** data-ops@globexbiotech.example.com
**Region:** Global (HQ in Boston, offices in Frankfurt and São Paulo)

## Data Requirements

We need access to MIDAS pharmaceutical sales data for our competitive intelligence and market access teams. Specifically:

- **Countries:** United States, Germany, and Brazil
- **Therapeutic Areas:** Oncology and Cardiovascular only
- **Data Elements:** We need molecule-level sales volumes, market share by channel, and revenue data (we have an NDA in place for revenue access)
- **Time Period:** Rolling 24 months from the current date
- **Channels:** All available channels (retail, hospital, specialty)
- **Update Frequency:** Monthly, within 48 hours of MIDAS refresh

## Infrastructure Preferences

- **Cloud Provider:** AWS
- **Region:** us-east-1 (primary), eu-central-1 (Frankfurt office)
- **Connectivity:** We require AWS PrivateLink — no public internet exposure
- **Our Snowflake Account:** GLOBEX_BIOTECH_PROD (us-east-1)

## Security & Compliance

- All access must be through our corporate VPN (IP ranges: 10.50.0.0/16, 172.20.0.0/16)
- MFA required for all data access
- No PII or prescriber-level data — we only need aggregated product/molecule data
- Must comply with GDPR for German data access
- 7-year audit log retention for pharma regulatory compliance

## Additional Notes

Our analytics team uses Snowflake and DBT internally. We'd prefer a Snowflake Secure Share so our team can query MIDAS data directly from our existing warehouse without ETL overhead.

We're also interested in adding Japan and South Korea data in Q3 2025, so please design the access scopes to be extensible.

---

*Please route this request to the MIDAS data engineering team for provisioning.*

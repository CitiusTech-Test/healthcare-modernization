# Globex BioTech International — Customer Provisioning
# Generated from: onboarding/configs/completed/globex_biotech_international.yml
# Contract: CNT-2025-0089 | Tier: Enterprise

locals {
  globex = {
    customer_name       = "Globex BioTech International"
    customer_id         = "CUST-GBI-001"
    customer_short_name = "GLOBEX"
    customer_short_lower = "globex"
  }
}

# --- Snowflake Share ---
module "globex_snowflake_share" {
  source = "../../modules/snowflake_share"

  share_name               = "MIDAS_SHARE_GLOBEX_BIOTECH"
  customer_name            = local.globex.customer_name
  customer_id              = local.globex.customer_id
  customer_short_name      = local.globex.customer_short_name
  consumer_account_locator = "GLOBEX_BIOTECH_PROD"
  database_name            = "MIDAS_PROD"
  schema_names             = ["MARTS_DELIVERY", "MARTS_CORE"]
  shared_tables = [
    "MIDAS_PROD.MARTS_DELIVERY.RPT_CUSTOMER_DATA_SHARE",
    "MIDAS_PROD.MARTS_CORE.DIM_PRODUCT_MASTER",
  ]
}

# --- AWS PrivateLink (US-East-1 Primary) ---
module "globex_privatelink_primary" {
  source = "../../modules/aws_privatelink"

  customer_name                = local.globex.customer_name
  customer_id                  = local.globex.customer_id
  customer_short_name          = local.globex.customer_short_lower
  vpc_id                       = var.midas_vpc_id
  subnet_ids                   = var.midas_private_subnet_ids
  snowflake_privatelink_service = "com.amazonaws.vpce.us-east-1.vpce-svc-midas-prod"
  allowed_ip_ranges            = ["10.50.0.0/16", "172.20.0.0/16"]
  custom_domain                = "midas-share.globexbiotech.internal"
}

# --- IAM Cross-Account Access ---
module "globex_iam" {
  source = "../../modules/iam"

  customer_name          = local.globex.customer_name
  customer_id            = local.globex.customer_id
  customer_short_name    = local.globex.customer_short_lower
  customer_aws_principal = "arn:aws:iam::345678901234:root"
  external_id            = "MIDAS-GLOBEX-2025"
  share_bucket_name      = var.midas_share_bucket
  kms_key_arn            = var.midas_kms_key_arn
  audit_retention_days   = 2555
}

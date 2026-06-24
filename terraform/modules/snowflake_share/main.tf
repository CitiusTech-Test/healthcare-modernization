# Snowflake Share Module
# Creates and configures a Snowflake Secure Data Share for a MIDAS customer.

terraform {
  required_providers {
    snowflake = {
      source  = "Snowflake-Labs/snowflake"
      version = "~> 0.96"
    }
  }
}

# --- Share ---
resource "snowflake_share" "customer_share" {
  name     = var.share_name
  accounts = [var.consumer_account_locator]
  comment  = "MIDAS data share for ${var.customer_name} (${var.customer_id})"
}

# --- Database Grant to Share ---
resource "snowflake_grant_privileges_to_share" "database_usage" {
  to_share    = snowflake_share.customer_share.name
  privileges  = ["USAGE"]
  on_database = var.database_name
}

# --- Schema Grant to Share ---
resource "snowflake_grant_privileges_to_share" "schema_usage" {
  for_each = toset(var.schema_names)

  to_share   = snowflake_share.customer_share.name
  privileges = ["USAGE"]
  on_schema  = "${var.database_name}.${each.value}"
}

# --- Table Grants to Share ---
resource "snowflake_grant_privileges_to_share" "table_select" {
  for_each = toset(var.shared_tables)

  to_share   = snowflake_share.customer_share.name
  privileges = ["SELECT"]
  on_table   = each.value
}

# --- Reader Role ---
resource "snowflake_role" "reader_role" {
  name    = "MIDAS_READER_${var.customer_short_name}"
  comment = "Read-only access to MIDAS share for ${var.customer_name}"
}

resource "snowflake_grant_privileges_to_role" "database_usage" {
  privileges = ["USAGE"]
  role_name  = snowflake_role.reader_role.name

  on_account_object {
    object_type = "DATABASE"
    object_name = var.database_name
  }
}

resource "snowflake_grant_privileges_to_role" "schema_usage" {
  for_each = toset(var.schema_names)

  privileges = ["USAGE"]
  role_name  = snowflake_role.reader_role.name

  on_schema {
    schema_name = "${var.database_name}.${each.value}"
  }
}

# --- Monitor Role ---
resource "snowflake_role" "monitor_role" {
  name    = "MIDAS_MONITOR_${var.customer_short_name}"
  comment = "Monitoring access to MIDAS share for ${var.customer_name}"
}

resource "snowflake_grant_privileges_to_role" "monitor_database" {
  privileges = ["MONITOR"]
  role_name  = snowflake_role.monitor_role.name

  on_account_object {
    object_type = "DATABASE"
    object_name = var.database_name
  }
}

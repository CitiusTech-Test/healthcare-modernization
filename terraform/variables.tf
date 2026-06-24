variable "environment" {
  description = "Deployment environment (dev, staging, prod)"
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be dev, staging, or prod."
  }
}

variable "snowflake_organization" {
  description = "Snowflake organization name"
  type        = string
  sensitive   = true
}

variable "snowflake_account" {
  description = "Snowflake account name"
  type        = string
  sensitive   = true
}

variable "snowflake_user" {
  description = "Snowflake admin user for provisioning"
  type        = string
  sensitive   = true
}

variable "aws_region" {
  description = "Primary AWS region for PrivateLink endpoints"
  type        = string
  default     = "us-east-1"
}

variable "customer_configs" {
  description = "Map of customer configurations parsed from onboarding YAML files"
  type = map(object({
    customer_name    = string
    customer_id      = string
    tier             = string
    share_name       = string
    account_locator  = string
    cloud_provider   = string
    cloud_region     = string
    countries        = list(string)
    therapeutic_areas = list(string)
    pii_access       = bool
    revenue_access   = bool
    volume_access    = bool
    sensitivity_ceiling = string
    ingress_type     = string
    allowed_ip_ranges = list(string)
    require_mfa      = bool
    audit_retention_days = number
  }))
  default = {}
}

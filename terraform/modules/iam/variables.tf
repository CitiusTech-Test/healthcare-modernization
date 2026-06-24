variable "customer_name" {
  description = "Full customer name"
  type        = string
}

variable "customer_id" {
  description = "MIDAS customer identifier"
  type        = string
}

variable "customer_short_name" {
  description = "Short customer name for resource naming (lowercase, no spaces)"
  type        = string
}

variable "customer_aws_principal" {
  description = "Customer AWS account principal ARN for cross-account trust"
  type        = string
}

variable "external_id" {
  description = "STS external ID for secure cross-account access"
  type        = string
}

variable "share_bucket_name" {
  description = "S3 bucket name for Snowflake share data"
  type        = string
}

variable "kms_key_arn" {
  description = "KMS key ARN for share data encryption"
  type        = string
}

variable "audit_retention_days" {
  description = "CloudWatch log retention in days"
  type        = number
  default     = 2555
}

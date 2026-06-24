variable "midas_vpc_id" {
  description = "VPC ID for MIDAS production environment"
  type        = string
}

variable "midas_private_subnet_ids" {
  description = "Private subnet IDs for VPC endpoints"
  type        = list(string)
}

variable "midas_share_bucket" {
  description = "S3 bucket for Snowflake share data staging"
  type        = string
  default     = "midas-share-data-prod"
}

variable "midas_kms_key_arn" {
  description = "KMS key ARN for share data encryption"
  type        = string
}

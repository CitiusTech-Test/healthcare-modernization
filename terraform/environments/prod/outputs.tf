# --- Globex BioTech Outputs ---
output "globex_share_name" {
  description = "Snowflake share name for Globex BioTech"
  value       = module.globex_snowflake_share.share_name
}

output "globex_reader_role" {
  description = "Snowflake reader role for Globex BioTech"
  value       = module.globex_snowflake_share.reader_role_name
}

output "globex_privatelink_endpoint" {
  description = "VPC endpoint DNS for Globex BioTech PrivateLink"
  value       = module.globex_privatelink_primary.endpoint_dns
}

output "globex_iam_role_arn" {
  description = "IAM role ARN for Globex BioTech cross-account access"
  value       = module.globex_iam.role_arn
}

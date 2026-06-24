output "share_name" {
  description = "Name of the created Snowflake share"
  value       = snowflake_share.customer_share.name
}

output "reader_role_name" {
  description = "Name of the reader role"
  value       = snowflake_role.reader_role.name
}

output "monitor_role_name" {
  description = "Name of the monitor role"
  value       = snowflake_role.monitor_role.name
}

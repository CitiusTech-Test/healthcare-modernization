output "vpc_endpoint_id" {
  description = "ID of the VPC endpoint"
  value       = aws_vpc_endpoint.snowflake_privatelink.id
}

output "security_group_id" {
  description = "ID of the security group"
  value       = aws_security_group.share_endpoint.id
}

output "endpoint_dns" {
  description = "DNS name of the VPC endpoint"
  value       = aws_vpc_endpoint.snowflake_privatelink.dns_entry[0]["dns_name"]
}

output "private_zone_id" {
  description = "Route53 private hosted zone ID (if custom domain configured)"
  value       = var.custom_domain != null ? aws_route53_zone.private_zone[0].zone_id : null
}

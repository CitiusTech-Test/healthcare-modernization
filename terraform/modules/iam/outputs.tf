output "role_arn" {
  description = "ARN of the cross-account share access role"
  value       = aws_iam_role.share_access.arn
}

output "policy_arn" {
  description = "ARN of the read-only share policy"
  value       = aws_iam_policy.share_readonly.arn
}

output "audit_log_group" {
  description = "CloudWatch log group for share audit"
  value       = aws_cloudwatch_log_group.share_audit.name
}

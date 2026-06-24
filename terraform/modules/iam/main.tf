# IAM Module
# Creates AWS IAM roles and policies for MIDAS data share cross-account access.

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.50"
    }
  }
}

# --- IAM Role for Cross-Account Share Access ---
resource "aws_iam_role" "share_access" {
  name = "midas-share-${var.customer_short_name}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          AWS = var.customer_aws_principal
        }
        Action = "sts:AssumeRole"
        Condition = {
          StringEquals = {
            "sts:ExternalId" = var.external_id
          }
        }
      }
    ]
  })

  tags = {
    Customer   = var.customer_name
    CustomerId = var.customer_id
  }
}

# --- Read-Only Policy ---
resource "aws_iam_policy" "share_readonly" {
  name        = "midas-share-readonly-${var.customer_short_name}"
  description = "Read-only access to MIDAS data share resources for ${var.customer_name}"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "AllowSnowflakeShareAccess"
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:GetObjectVersion",
          "s3:ListBucket",
        ]
        Resource = [
          "arn:aws:s3:::${var.share_bucket_name}",
          "arn:aws:s3:::${var.share_bucket_name}/*",
        ]
      },
      {
        Sid    = "AllowKMSDecrypt"
        Effect = "Allow"
        Action = [
          "kms:Decrypt",
          "kms:DescribeKey",
        ]
        Resource = [var.kms_key_arn]
      }
    ]
  })

  tags = {
    Customer   = var.customer_name
    CustomerId = var.customer_id
  }
}

resource "aws_iam_role_policy_attachment" "share_readonly" {
  role       = aws_iam_role.share_access.name
  policy_arn = aws_iam_policy.share_readonly.arn
}

# --- CloudWatch Logging for Audit ---
resource "aws_cloudwatch_log_group" "share_audit" {
  name              = "/midas/share-audit/${var.customer_short_name}"
  retention_in_days = var.audit_retention_days

  tags = {
    Customer   = var.customer_name
    CustomerId = var.customer_id
  }
}

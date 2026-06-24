# AWS PrivateLink Module
# Creates VPC endpoints and security groups for secure MIDAS data share access.

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.50"
    }
  }
}

# --- Security Group for Share Endpoint ---
resource "aws_security_group" "share_endpoint" {
  name_prefix = "midas-share-${var.customer_short_name}-"
  vpc_id      = var.vpc_id
  description = "Security group for MIDAS data share PrivateLink endpoint - ${var.customer_name}"

  ingress {
    description = "Allow inbound from customer IP ranges"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = var.allowed_ip_ranges
  }

  egress {
    description = "Allow outbound to Snowflake"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name       = "midas-share-${var.customer_short_name}"
    Customer   = var.customer_name
    CustomerId = var.customer_id
  }

  lifecycle {
    create_before_destroy = true
  }
}

# --- VPC Endpoint for Snowflake PrivateLink ---
resource "aws_vpc_endpoint" "snowflake_privatelink" {
  vpc_id              = var.vpc_id
  service_name        = var.snowflake_privatelink_service
  vpc_endpoint_type   = "Interface"
  subnet_ids          = var.subnet_ids
  security_group_ids  = [aws_security_group.share_endpoint.id]
  private_dns_enabled = true

  tags = {
    Name       = "midas-snowflake-${var.customer_short_name}"
    Customer   = var.customer_name
    CustomerId = var.customer_id
  }
}

# --- Route53 Private Hosted Zone (if custom domain requested) ---
resource "aws_route53_zone" "private_zone" {
  count = var.custom_domain != null ? 1 : 0

  name = var.custom_domain

  vpc {
    vpc_id = var.vpc_id
  }

  tags = {
    Name       = "midas-share-${var.customer_short_name}"
    Customer   = var.customer_name
    CustomerId = var.customer_id
  }
}

resource "aws_route53_record" "endpoint_alias" {
  count = var.custom_domain != null ? 1 : 0

  zone_id = aws_route53_zone.private_zone[0].zone_id
  name    = var.custom_domain
  type    = "CNAME"
  ttl     = 300
  records = [aws_vpc_endpoint.snowflake_privatelink.dns_entry[0]["dns_name"]]
}

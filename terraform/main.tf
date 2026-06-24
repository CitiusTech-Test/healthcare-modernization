terraform {
  required_version = ">= 1.9.0"

  required_providers {
    snowflake = {
      source  = "Snowflake-Labs/snowflake"
      version = "~> 0.96"
    }
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.50"
    }
  }

  backend "s3" {
    bucket         = "midas-terraform-state"
    key            = "customer-provisioning/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "midas-terraform-locks"
    encrypt        = true
  }
}

provider "snowflake" {
  organization_name = var.snowflake_organization
  account_name      = var.snowflake_account
  user              = var.snowflake_user
  role              = "MIDAS_ADMIN"
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "midas-data-platform"
      ManagedBy   = "terraform"
      Environment = var.environment
    }
  }
}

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

variable "vpc_id" {
  description = "VPC ID for the PrivateLink endpoint"
  type        = string
}

variable "subnet_ids" {
  description = "Subnet IDs for the VPC endpoint"
  type        = list(string)
}

variable "snowflake_privatelink_service" {
  description = "Snowflake PrivateLink VPC endpoint service name"
  type        = string
}

variable "allowed_ip_ranges" {
  description = "CIDR blocks allowed to access the endpoint"
  type        = list(string)
}

variable "custom_domain" {
  description = "Optional custom DNS domain for the endpoint"
  type        = string
  default     = null
}

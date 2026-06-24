variable "share_name" {
  description = "Name of the Snowflake share"
  type        = string
}

variable "customer_name" {
  description = "Full customer name"
  type        = string
}

variable "customer_id" {
  description = "MIDAS customer identifier"
  type        = string
}

variable "customer_short_name" {
  description = "Short customer name for role naming (uppercase, no spaces)"
  type        = string
}

variable "consumer_account_locator" {
  description = "Snowflake account locator for the share consumer"
  type        = string
}

variable "database_name" {
  description = "Source database name"
  type        = string
  default     = "MIDAS_PROD"
}

variable "schema_names" {
  description = "List of schemas to include in the share"
  type        = list(string)
  default     = ["MARTS_DELIVERY"]
}

variable "shared_tables" {
  description = "Fully qualified table names to share"
  type        = list(string)
}

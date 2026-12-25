variable "name_prefix" {
  description = "Prefix of the role names."
  type        = string
}

variable "aws_region" {
  description = "Region of the Lambda log groups."
  type        = string
}

variable "account_id" {
  description = "Account that owns the Lambda log groups."
  type        = string
}

variable "links_table_arn" {
  description = "ARN of the links table."
  type        = string
}

variable "click_events_table_arn" {
  description = "ARN of the processed click events table."
  type        = string
}

variable "clicks_queue_arn" {
  description = "ARN of the clicks queue."
  type        = string
}

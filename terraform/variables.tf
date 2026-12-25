variable "aws_region" {
  description = "AWS region to deploy to."
  type        = string
  default     = "eu-west-3"

  validation {
    condition     = can(regex("^[a-z]{2}(-[a-z]+)+-[0-9]$", var.aws_region))
    error_message = "aws_region must look like eu-west-3."
  }
}

variable "project_name" {
  description = "Prefix used in the name of every resource."
  type        = string
  default     = "url-shortener"

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,24}$", var.project_name))
    error_message = "project_name must be 3 to 25 characters: lowercase letters, digits and hyphens."
  }
}

variable "environment" {
  description = "Environment name, also used as the API Gateway stage name."
  type        = string

  validation {
    condition     = contains(["local", "dev", "prod"], var.environment)
    error_message = "environment must be local, dev or prod."
  }
}

variable "localstack_endpoint" {
  description = "LocalStack URL. Leave it null to deploy to a real AWS account."
  type        = string
  default     = null

  validation {
    condition     = var.localstack_endpoint == null || can(regex("^http://localhost:[0-9]+$", var.localstack_endpoint))
    error_message = "localstack_endpoint must be null or look like http://localhost:4566."
  }
}

variable "log_retention_days" {
  description = "How long CloudWatch keeps the Lambda logs."
  type        = number
  default     = 14

  validation {
    condition     = contains([1, 3, 5, 7, 14, 30, 60, 90, 180, 365], var.log_retention_days)
    error_message = "log_retention_days must be a retention period supported by CloudWatch Logs."
  }
}

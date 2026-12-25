variable "name_prefix" {
  description = "Prefix of the function names."
  type        = string
}

variable "source_dir" {
  description = "Folder that contains the Python code."
  type        = string
}

variable "build_dir" {
  description = "Folder where the zip packages are written."
  type        = string
}

variable "role_arns" {
  description = "Execution role ARN of each function, by function name."
  type        = map(string)
}

variable "log_retention_days" {
  description = "How long CloudWatch keeps the logs."
  type        = number
}

variable "links_table_name" {
  description = "Name of the links table."
  type        = string
}

variable "click_events_table_name" {
  description = "Name of the processed click events table."
  type        = string
}

variable "clicks_queue_url" {
  description = "URL of the clicks queue."
  type        = string
}

variable "clicks_queue_arn" {
  description = "ARN of the clicks queue."
  type        = string
}

variable "api_base_url" {
  description = "Base URL of the API, used to build the short links."
  type        = string
}

variable "allowed_origin" {
  description = "Website origin allowed to call the API (CORS)."
  type        = string
}

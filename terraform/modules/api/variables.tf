variable "name_prefix" {
  description = "Prefix of the API name."
  type        = string
}

variable "stage_name" {
  description = "Name of the API stage."
  type        = string
}

variable "allowed_origin" {
  description = "Website origin allowed to call the API (CORS)."
  type        = string
}

variable "functions" {
  description = "Functions behind the API: create-link, redirect and get-stats."
  type = map(object({
    name       = string
    invoke_arn = string
  }))
}

variable "bucket_name" {
  description = "Name of the website bucket."
  type        = string
}

variable "source_dir" {
  description = "Folder that contains the website files."
  type        = string
}

variable "api_base_url" {
  description = "Base URL of the API, written to config.js."
  type        = string
}

variable "name_prefix" {
  description = "Prefix of the queue names."
  type        = string
}

variable "consumer_timeout_seconds" {
  description = "Timeout of the Lambda function that reads the queue."
  type        = number
}

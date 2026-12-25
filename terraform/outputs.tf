output "api_url" {
  description = "Base URL of the API."
  value       = local.api_base_url
}

output "site_url" {
  description = "URL of the static website."
  value       = local.site_url
}

output "links_table_name" {
  description = "DynamoDB table that stores the links."
  value       = module.dynamodb.links_table_name
}

output "clicks_queue_url" {
  description = "SQS queue that receives the click events."
  value       = module.queue.queue_url
}

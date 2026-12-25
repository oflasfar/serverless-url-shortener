output "links_table_name" {
  description = "Name of the links table."
  value       = aws_dynamodb_table.links.name
}

output "links_table_arn" {
  description = "ARN of the links table."
  value       = aws_dynamodb_table.links.arn
}

output "click_events_table_name" {
  description = "Name of the processed click events table."
  value       = aws_dynamodb_table.click_events.name
}

output "click_events_table_arn" {
  description = "ARN of the processed click events table."
  value       = aws_dynamodb_table.click_events.arn
}

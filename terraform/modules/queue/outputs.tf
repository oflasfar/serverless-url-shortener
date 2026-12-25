output "queue_url" {
  description = "URL of the clicks queue."
  value       = aws_sqs_queue.clicks.url
}

output "queue_arn" {
  description = "ARN of the clicks queue."
  value       = aws_sqs_queue.clicks.arn
}

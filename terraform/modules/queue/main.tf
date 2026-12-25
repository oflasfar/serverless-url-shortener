resource "aws_sqs_queue" "clicks" {
  name                    = "${var.name_prefix}-clicks"
  sqs_managed_sse_enabled = true

  # AWS recommends at least 6 times the timeout of the Lambda consumer
  visibility_timeout_seconds = var.consumer_timeout_seconds * 6

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.dead_letter.arn
    maxReceiveCount     = 3
  })
}

# Messages that failed 3 times are kept here for 14 days
resource "aws_sqs_queue" "dead_letter" {
  name                      = "${var.name_prefix}-clicks-dlq"
  sqs_managed_sse_enabled   = true
  message_retention_seconds = 14 * 24 * 3600
}

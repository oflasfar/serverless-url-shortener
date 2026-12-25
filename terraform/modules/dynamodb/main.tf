# One item per short link, with its click counter.
# Encryption at rest is always on, with a free key owned by AWS.
resource "aws_dynamodb_table" "links" {
  name         = "${var.name_prefix}-links"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "code"

  attribute {
    name = "code"
    type = "S"
  }

  point_in_time_recovery {
    enabled = true
  }
}

# IDs of the SQS messages already counted. DynamoDB deletes them after expires_at.
resource "aws_dynamodb_table" "click_events" {
  name         = "${var.name_prefix}-click-events"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "message_id"

  attribute {
    name = "message_id"
    type = "S"
  }

  ttl {
    attribute_name = "expires_at"
    enabled        = true
  }

  point_in_time_recovery {
    enabled = true
  }
}

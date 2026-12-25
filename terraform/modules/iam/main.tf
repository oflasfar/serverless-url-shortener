locals {
  # What each function is allowed to do, on top of writing its own logs
  permissions = {
    create-link = [
      { actions = ["dynamodb:PutItem"], resource = var.links_table_arn },
    ]
    redirect = [
      { actions = ["dynamodb:GetItem"], resource = var.links_table_arn },
      { actions = ["sqs:SendMessage"], resource = var.clicks_queue_arn },
    ]
    get-stats = [
      { actions = ["dynamodb:GetItem"], resource = var.links_table_arn },
    ]
    process-clicks = [
      { actions = ["dynamodb:UpdateItem"], resource = var.links_table_arn },
      { actions = ["dynamodb:PutItem"], resource = var.click_events_table_arn },
      {
        actions  = ["sqs:ReceiveMessage", "sqs:DeleteMessage", "sqs:GetQueueAttributes"]
        resource = var.clicks_queue_arn
      },
    ]
  }

  log_group_arn_prefix = "arn:aws:logs:${var.aws_region}:${var.account_id}:log-group:/aws/lambda/${var.name_prefix}"
}

data "aws_iam_policy_document" "assume_role" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

data "aws_iam_policy_document" "function" {
  for_each = local.permissions

  statement {
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["${local.log_group_arn_prefix}-${each.key}:*"]
  }

  dynamic "statement" {
    for_each = each.value

    content {
      actions   = statement.value.actions
      resources = [statement.value.resource]
    }
  }
}

resource "aws_iam_role" "function" {
  for_each = local.permissions

  name               = "${var.name_prefix}-${each.key}"
  assume_role_policy = data.aws_iam_policy_document.assume_role.json
}

resource "aws_iam_role_policy" "function" {
  for_each = local.permissions

  name   = "permissions"
  role   = aws_iam_role.function[each.key].id
  policy = data.aws_iam_policy_document.function[each.key].json
}

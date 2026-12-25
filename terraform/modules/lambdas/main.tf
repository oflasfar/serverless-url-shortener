locals {
  timeout_seconds = 10

  functions = {
    create-link = {
      module = "create_link"
      environment = {
        LINKS_TABLE    = var.links_table_name
        API_BASE_URL   = var.api_base_url
        ALLOWED_ORIGIN = var.allowed_origin
      }
    }
    redirect = {
      module = "redirect"
      environment = {
        LINKS_TABLE      = var.links_table_name
        CLICKS_QUEUE_URL = var.clicks_queue_url
        ALLOWED_ORIGIN   = var.allowed_origin
      }
    }
    get-stats = {
      module = "get_stats"
      environment = {
        LINKS_TABLE    = var.links_table_name
        ALLOWED_ORIGIN = var.allowed_origin
      }
    }
    process-clicks = {
      module = "process_clicks"
      environment = {
        LINKS_TABLE        = var.links_table_name
        CLICK_EVENTS_TABLE = var.click_events_table_name
      }
    }
  }
}

# Each package only contains the code of its function and the shared helpers.
# boto3 is already included in the Lambda runtime.
data "archive_file" "function" {
  for_each = local.functions

  type        = "zip"
  output_path = "${var.build_dir}/${each.key}.zip"

  dynamic "source" {
    for_each = toset(["${each.value.module}.py", "common.py"])

    content {
      filename = source.value
      content  = file("${var.source_dir}/${source.value}")
    }
  }
}

resource "aws_cloudwatch_log_group" "function" {
  for_each = local.functions

  name              = "/aws/lambda/${var.name_prefix}-${each.key}"
  retention_in_days = var.log_retention_days
}

resource "aws_lambda_function" "function" {
  for_each = local.functions

  function_name    = "${var.name_prefix}-${each.key}"
  role             = var.role_arns[each.key]
  runtime          = "python3.13"
  handler          = "${each.value.module}.lambda_handler"
  filename         = data.archive_file.function[each.key].output_path
  source_code_hash = data.archive_file.function[each.key].output_base64sha256
  timeout          = local.timeout_seconds
  memory_size      = 256

  environment {
    variables = each.value.environment
  }

  # Otherwise Lambda creates the log group itself, without retention
  depends_on = [aws_cloudwatch_log_group.function]
}

resource "aws_lambda_event_source_mapping" "clicks" {
  event_source_arn = var.clicks_queue_arn
  function_name    = aws_lambda_function.function["process-clicks"].arn
  batch_size       = 10

  # Lets the function report which messages of a batch failed
  function_response_types = ["ReportBatchItemFailures"]
}

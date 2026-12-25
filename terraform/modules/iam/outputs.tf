output "role_arns" {
  description = "Execution role ARN of each function, by function name."
  value       = { for name, role in aws_iam_role.function : name => role.arn }

  # AWS checks the SQS permissions when the event source mapping is created
  depends_on = [aws_iam_role_policy.function]
}

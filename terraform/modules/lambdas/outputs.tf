output "api_functions" {
  description = "Name and invoke ARN of the functions called by API Gateway."
  value = {
    for name in ["create-link", "redirect", "get-stats"] : name => {
      name       = aws_lambda_function.function[name].function_name
      invoke_arn = aws_lambda_function.function[name].invoke_arn
    }
  }
}

output "timeout_seconds" {
  description = "Timeout shared by all the functions."
  value       = local.timeout_seconds
}

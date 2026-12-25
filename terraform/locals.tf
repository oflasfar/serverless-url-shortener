data "aws_caller_identity" "current" {}

locals {
  use_localstack = var.localstack_endpoint != null
  name_prefix    = "${var.project_name}-${var.environment}"

  # LocalStack serves the API and the website on its own hostnames
  api_base_url = (
    local.use_localstack
    ? "${coalesce(var.localstack_endpoint, "unused")}/_aws/execute-api/${module.api.rest_api_id}/${var.environment}"
    : "https://${module.api.rest_api_id}.execute-api.${var.aws_region}.amazonaws.com/${var.environment}"
  )
  site_url = (
    local.use_localstack
    ? replace(coalesce(var.localstack_endpoint, "unused"), "localhost", "${module.s3_site.bucket_name}.s3-website.localhost.localstack.cloud")
    : "http://${module.s3_site.website_endpoint}"
  )
}

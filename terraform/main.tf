module "dynamodb" {
  source = "./modules/dynamodb"

  name_prefix = local.name_prefix
}

module "queue" {
  source = "./modules/queue"

  name_prefix              = local.name_prefix
  consumer_timeout_seconds = module.lambdas.timeout_seconds
}

module "iam" {
  source = "./modules/iam"

  name_prefix            = local.name_prefix
  aws_region             = var.aws_region
  account_id             = data.aws_caller_identity.current.account_id
  links_table_arn        = module.dynamodb.links_table_arn
  click_events_table_arn = module.dynamodb.click_events_table_arn
  clicks_queue_arn       = module.queue.queue_arn
}

module "lambdas" {
  source = "./modules/lambdas"

  name_prefix             = local.name_prefix
  source_dir              = "${path.root}/../src"
  build_dir               = "${path.root}/build"
  role_arns               = module.iam.role_arns
  log_retention_days      = var.log_retention_days
  links_table_name        = module.dynamodb.links_table_name
  click_events_table_name = module.dynamodb.click_events_table_name
  clicks_queue_url        = module.queue.queue_url
  clicks_queue_arn        = module.queue.queue_arn
  api_base_url            = local.api_base_url
  allowed_origin          = local.site_url
}

module "api" {
  source = "./modules/api"

  name_prefix    = local.name_prefix
  stage_name     = var.environment
  allowed_origin = local.site_url
  functions      = module.lambdas.api_functions
}

module "s3_site" {
  source = "./modules/s3_site"

  # Bucket names are global on AWS, the account ID keeps this one unique
  bucket_name  = "${local.name_prefix}-site-${data.aws_caller_identity.current.account_id}"
  source_dir   = "${path.root}/../web"
  api_base_url = local.api_base_url
}

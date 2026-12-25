output "bucket_name" {
  description = "Name of the website bucket."
  value       = aws_s3_bucket.site.id
}

output "website_endpoint" {
  description = "Website hostname on AWS."
  value       = aws_s3_bucket_website_configuration.site.website_endpoint
}

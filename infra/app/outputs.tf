output "web_url" {
  value = "https://${aws_cloudfront_distribution.web.domain_name}"
}

output "api_url" {
  value = aws_apigatewayv2_api.http.api_endpoint
}

output "user_pool_id" {
  value = aws_cognito_user_pool.users.id
}

output "client_id" {
  value = aws_cognito_user_pool_client.web.id
}

output "originals_bucket" {
  value = aws_s3_bucket.originals.bucket
}

output "results_bucket" {
  value = aws_s3_bucket.results.bucket
}

output "distribution_id" {
  value = aws_cloudfront_distribution.web.id
}

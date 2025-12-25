# outputs.tf
# Outputs for Budget App AWS Infrastructure

# API Gateway
output "api_gateway_url" {
  description = "URL of the API Gateway endpoint (update this in your frontend)"
  value       = aws_apigatewayv2_api.api.api_endpoint
}

# CloudFront
output "cloudfront_url" {
  description = "CloudFront distribution URL for the frontend"
  value       = "https://${aws_cloudfront_distribution.frontend.domain_name}"
}

output "cloudfront_distribution_id" {
  description = "CloudFront distribution ID (for cache invalidation)"
  value       = aws_cloudfront_distribution.frontend.id
}

# S3
output "frontend_bucket_name" {
  description = "S3 bucket name for frontend deployment"
  value       = aws_s3_bucket.frontend.id
}

# Lambda
output "lambda_function_name" {
  description = "Lambda function name (for deployment updates)"
  value       = aws_lambda_function.api.function_name
}

# SSM Parameter paths (for reference)
output "ssm_parameter_paths" {
  description = "SSM Parameter Store paths for infrastructure values"
  value = {
    api_gateway_url    = "/${var.project_name}/${var.environment}/api-gateway-url"
    cloudfront_url     = "/${var.project_name}/${var.environment}/cloudfront-url"
    cloudfront_id      = "/${var.project_name}/${var.environment}/cloudfront-distribution-id"
    s3_bucket          = "/${var.project_name}/${var.environment}/frontend-bucket-name"
    lambda_function    = "/${var.project_name}/${var.environment}/lambda-function-name"
  }
}

# Deployment commands
output "next_steps" {
  description = "Next steps after terraform apply"
  value       = <<-EOT

    ============================================
    INFRASTRUCTURE DEPLOYED! Automated Deployment Setup:
    ============================================

    1. Save outputs for recovery (run from project root):
       ./scripts/save-infra-outputs.sh

    2. Set GitHub repository variables (run from either repo):
       cd simple_budget-ui  # or simple_budget
       gh variable set API_GATEWAY_URL --body "${aws_apigatewayv2_api.api.api_endpoint}"
       gh variable set CLOUDFRONT_DISTRIBUTION_ID --body "${aws_cloudfront_distribution.frontend.id}"
       gh variable set S3_BUCKET_NAME --body "${aws_s3_bucket.frontend.id}"
       gh variable set LAMBDA_FUNCTION_NAME --body "${aws_lambda_function.api.function_name}"

    3. Push code to auto-deploy via GitHub Actions:
       - Backend: Push to simple_budget/ main/feature branches
       - Frontend: Push to simple_budget-ui/ main/feature branches

    Your app is live at:
       ${aws_cloudfront_distribution.frontend.domain_name}

    API Endpoint:
       ${aws_apigatewayv2_api.api.api_endpoint}

    View infrastructure parameters:
       aws ssm get-parameters-by-path --path /${var.project_name}/${var.environment}/

    Note: Manual Lambda/S3 uploads are no longer needed - GitHub Actions handles all deployments.
    ============================================
  EOT
}

# Assets bucket outputs
output "assets_bucket_name" {
  description = "S3 bucket name for story assets"
  value       = aws_s3_bucket.assets.id
}

output "assets_cdn_url" {
  description = "CloudFront URL for story assets"
  value       = "https://${aws_cloudfront_distribution.assets.domain_name}"
}

output "assets_cdn_distribution_id" {
  description = "CloudFront distribution ID for assets"
  value       = aws_cloudfront_distribution.assets.id
}

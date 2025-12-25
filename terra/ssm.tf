# ssm.tf
# SSM Parameter Store for persisting infrastructure outputs
# These can be referenced by applications and survive code updates

resource "aws_ssm_parameter" "api_gateway_url" {
  name        = "/${var.project_name}/${var.environment}/api-gateway-url"
  description = "API Gateway endpoint URL"
  type        = "String"
  value       = aws_apigatewayv2_api.api.api_endpoint

  tags = {
    Name = "${var.project_name}-api-gateway-url"
  }
}

resource "aws_ssm_parameter" "cloudfront_url" {
  name        = "/${var.project_name}/${var.environment}/cloudfront-url"
  description = "CloudFront distribution URL"
  type        = "String"
  value       = "https://${aws_cloudfront_distribution.frontend.domain_name}"

  tags = {
    Name = "${var.project_name}-cloudfront-url"
  }
}

resource "aws_ssm_parameter" "cloudfront_distribution_id" {
  name        = "/${var.project_name}/${var.environment}/cloudfront-distribution-id"
  description = "CloudFront distribution ID for cache invalidation"
  type        = "String"
  value       = aws_cloudfront_distribution.frontend.id

  tags = {
    Name = "${var.project_name}-cloudfront-distribution-id"
  }
}

resource "aws_ssm_parameter" "frontend_bucket_name" {
  name        = "/${var.project_name}/${var.environment}/frontend-bucket-name"
  description = "S3 bucket name for frontend assets"
  type        = "String"
  value       = aws_s3_bucket.frontend.id

  tags = {
    Name = "${var.project_name}-frontend-bucket"
  }
}

resource "aws_ssm_parameter" "lambda_function_name" {
  name        = "/${var.project_name}/${var.environment}/lambda-function-name"
  description = "Lambda function name for backend deployments"
  type        = "String"
  value       = aws_lambda_function.api.function_name

  tags = {
    Name = "${var.project_name}-lambda-function-name"
  }
}

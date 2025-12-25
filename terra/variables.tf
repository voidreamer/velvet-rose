# variables.tf
# Variables for Velvet Rose - Dark Romance Interactive Platform
# Zero Cost Architecture: Lambda + S3/CloudFront + Supabase

variable "aws_region" {
  description = "AWS region to deploy resources"
  type        = string
  default     = "ca-central-1"
}

variable "project_name" {
  description = "Project name for resource naming"
  type        = string
  default     = "velvet-rose"
}

variable "environment" {
  description = "Environment (dev, staging, prod)"
  type        = string
  default     = "prod"
}


variable "supabase_jwt_secret" {
  description = "Supabase JWT Secret for verifying tokens"
  type        = string
  sensitive   = true
}

variable "database_url" {
  description = "Database connection string"
  type        = string
  sensitive   = true
}

# Lambda
variable "lambda_memory" {
  description = "Lambda function memory in MB (128 is cheapest, 256 is good balance)"
  type        = number
  default     = 256
}

variable "lambda_timeout" {
  description = "Lambda function timeout in seconds"
  type        = number
  default     = 30
}

# Frontend
variable "domain_name" {
  description = "Optional custom domain name (leave empty for CloudFront default)"
  type        = string
  default     = ""
}

# GitHub
variable "github_repository" {
  description = "GitHub repository in format 'owner/repo' for OIDC trust policy"
  type        = string
  default     = "*/*"  # Allow any repo by default - restrict in production
}


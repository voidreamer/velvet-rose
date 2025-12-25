# main.tf
# Velvet Rose - Dark Romance Interactive Platform
# Zero Cost Architecture: Lambda (no VPC) + Supabase + S3/CloudFront

terraform {
  required_version = ">= 1.2"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.4"
    }
  }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}

# Note: No VPC needed! Lambda connects directly to external DB (Supabase)
# This saves ~$32/month on NAT Gateway costs

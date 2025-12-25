# Budget App - AWS Infrastructure

Zero-cost serverless architecture for the family budget app.

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────────┐
│ CloudFront  │ ──▶ │ Lambda      │ ──▶ │ Supabase        │
│ (React UI)  │     │ (FastAPI)   │     │ (PostgreSQL)    │
└─────────────┘     └─────────────┘     └─────────────────┘
     ↑
     │
┌─────────────┐
│ S3 Bucket   │
│ (static)    │
└─────────────┘
```

## Cost Breakdown

| Service | Free Tier | After 12 months | Monthly Cost |
|---------|-----------|-----------------|--------------|
| Lambda | 1M req/mo | **Forever free** | $0 |
| API Gateway | 1M req/mo | $1.00/million | ~$0 |
| S3 | 5GB | $0.023/GB | ~$0 |
| CloudFront | 1TB | $0.085/GB | ~$0.10 |
| Supabase | Forever | Forever free | $0 |
| **Total** | | | **~$0-2/year** |

## Quick Start

```bash
# 1. Initialize and deploy
terraform init
terraform apply

# 2. Set your Supabase DATABASE_URL (from Supabase dashboard)
aws lambda update-function-configuration \
  --function-name budget-app-api \
  --environment "Variables={DATABASE_URL=postgresql://...,ENVIRONMENT=prod}"

# 3. Deploy backend (see terraform output for full commands)
# 4. Deploy frontend (see terraform output for full commands)
```

## Files

- `main.tf` - Provider configuration
- `lambda.tf` - Lambda + API Gateway
- `frontend.tf` - S3 + CloudFront
- `variables.tf` - Configuration variables
- `outputs.tf` - URLs and deployment commands

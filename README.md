# 🌹 Velvet Rose

A dark romance interactive fiction platform with branching narratives, atmospheric visuals, and gamification.

## Features

- 📖 **Interactive Stories** - Branching narratives with meaningful choices
- 🎨 **Atmospheric UI** - Dark, elegant design with animations
- 🎒 **Inventory System** - Collect and use items throughout stories
- 📚 **Lore Codex** - Unlock world-building entries
- 🏆 **Achievements** - Earn badges and XP
- 👥 **Social Features** - Leaderboards and leagues
- 🔐 **Authentication** - Google OAuth via Supabase

## Tech Stack

**Frontend:**
- Next.js 14 (App Router)
- TypeScript
- Framer Motion
- Zustand

**Backend:**
- Python 3.12
- FastAPI
- AWS Lambda

**Infrastructure:**
- AWS (S3, CloudFront, Lambda, API Gateway)
- Supabase (PostgreSQL + Auth)
- Terraform

## Getting Started

### Prerequisites

- Node.js 20+
- Python 3.12+
- AWS CLI configured
- Terraform 1.6+

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/velvet-rose.git
   cd velvet-rose
   ```

2. **Set up Supabase**
   - Create a project at [supabase.com](https://supabase.com)
   - Run the schema: `infrastructure/supabase/schema.sql`
   - Enable Google OAuth in Authentication → Providers

3. **Configure environment**
   ```bash
   cd frontend
   cp env.example .env.local
   # Fill in your Supabase credentials
   ```

4. **Run frontend**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

5. **Run backend locally**
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn main:app --reload --port 8000
   ```

## Deployment

### Infrastructure

```bash
cd terra
terraform init
terraform plan
terraform apply
```

### Automated Deployments

GitHub Actions automatically deploys:
- **Frontend** → S3 + CloudFront (on push to `frontend/`)
- **Backend** → Lambda (on push to `backend/`)

See [`.github/workflows/`](.github/workflows/) for workflow details.

## Project Structure

```
velvet-rose/
├── frontend/          # Next.js application
├── backend/           # Python FastAPI
├── terra/             # Terraform infrastructure
├── infrastructure/    # Supabase schema
└── .github/          # CI/CD workflows
```

## License

MIT

## Live Demo

🌐 **https://d2z9ljmiate9lv.cloudfront.net**

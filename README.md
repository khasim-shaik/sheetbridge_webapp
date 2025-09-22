# SheetBridge Web Application

A modern web application for seamlessly transferring data from Google Sheets to AWS Redshift.

## Overview

SheetBridge eliminates the complexity of moving data from Google Sheets to Redshift by providing a simple, user-friendly web interface. No more dealing with Google Apps Script limitations or OAuth verification issues.

## Features

- 📊 **Easy Google Sheets Connection** - Simply paste your sheet URL or authenticate with Google
- 🔐 **Secure Redshift Integration** - Encrypted credential storage and IAM role support
- 🎯 **Smart Column Mapping** - Automatic type detection with manual override options
- 📈 **Real-time Progress Tracking** - Monitor your data transfers in real-time
- 🔄 **Scheduled Transfers** - Set up recurring data syncs
- 📝 **Transfer History** - Complete audit trail of all data movements

## Tech Stack

### Frontend
- **Framework**: Next.js 14 with TypeScript
- **Styling**: Tailwind CSS + shadcn/ui components
- **State Management**: Zustand
- **API Client**: Axios with React Query

### Backend
- **API**: FastAPI (Python 3.11)
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Queue**: Celery with Redis
- **Authentication**: JWT with refresh tokens

### Infrastructure
- **Hosting**: Vercel (Frontend) + AWS ECS (Backend)
- **Storage**: AWS S3 for temporary data
- **Secrets**: AWS Secrets Manager
- **Monitoring**: CloudWatch + Sentry

## Project Structure

```
sheetbridge_webapp/
├── frontend/               # Next.js application
│   ├── app/               # App router pages
│   ├── components/        # Reusable React components
│   ├── lib/              # Utilities and helpers
│   └── public/           # Static assets
├── backend/               # FastAPI application
│   ├── app/              # Main application code
│   ├── routers/          # API endpoints
│   ├── models/           # Database models
│   ├── services/         # Business logic
│   └── tests/            # Test suite
├── infrastructure/        # IaC templates
│   ├── terraform/        # Terraform configs
│   └── docker/          # Docker configurations
└── docs/                 # Documentation
```

## Getting Started

### Prerequisites
- Node.js 18+ and npm
- Python 3.11+
- Docker and Docker Compose
- PostgreSQL 14+
- Redis 7+

### Local Development

1. Clone the repository:
```bash
git clone https://github.com/khasim-shaik/sheetbridge_webapp.git
cd sheetbridge_webapp
```

2. Set up the frontend:
```bash
cd frontend
npm install
npm run dev
```

3. Set up the backend:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

4. Start services with Docker Compose:
```bash
docker-compose up -d
```

5. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## Environment Variables

Create a `.env.local` file in the frontend directory:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Create a `.env` file in the backend directory:
```env
DATABASE_URL=postgresql://user:password@localhost/sheetbridge
REDIS_URL=redis://localhost:6379
JWT_SECRET=your-secret-key
AWS_REGION=us-east-2
```

## Deployment

### Frontend (Vercel)
```bash
cd frontend
vercel deploy
```

### Backend (AWS ECS)
```bash
cd infrastructure/terraform
terraform init
terraform apply
```

## Contributing

We welcome contributions! Please see our [Contributing Guide](docs/CONTRIBUTING.md) for details.

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Support

For issues and questions, please [open an issue](https://github.com/khasim-shaik/sheetbridge_webapp/issues) on GitHub.

---

Built with ❤️ to simplify data workflows
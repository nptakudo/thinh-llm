# Customer Support Chatbot MVP

A comprehensive LangGraph-powered customer support chatbot service built on Azure, designed for Singapore and Dubai markets.

## Overview

This repository contains the foundational infrastructure and application code for a customer support chatbot MVP. The system leverages Azure Container Apps, Azure OpenAI, and LangGraph to provide intelligent, scalable customer support automation.

## Architecture

- **Compute**: Azure Container Apps (auto-scaling 0-4 replicas)
- **Database**: Azure PostgreSQL Flexible Server
- **Storage**: Azure Blob Storage with lifecycle management
- **Registry**: Azure Container Registry
- **Observability**: Azure Monitor, Log Analytics, Application Insights
- **Security**: Azure Key Vault for secrets management

## Repository Structure

```
.
├── app/                    # Application code
│   ├── src/               # Source code
│   │   ├── main.py        # FastAPI application
│   │   ├── config.py      # Configuration management
│   │   ├── logging_config.py  # Structured logging setup
│   │   └── routes/        # API endpoints
│   └── tests/             # Test suite
├── infra/                 # Infrastructure as Code (Bicep)
│   ├── main.bicep         # Main deployment template
│   ├── modules/           # Reusable modules
│   └── params/            # Environment parameters
├── .github/workflows/     # CI/CD pipelines
│   ├── ci.yml            # Continuous integration
│   ├── deploy.yml        # Application deployment
│   └── infra-deploy.yml  # Infrastructure deployment
├── docs/                  # Documentation
│   ├── runbooks/         # Operational runbooks
│   └── observability/    # Monitoring specifications
├── Dockerfile            # Multi-stage container build
├── pyproject.toml        # Python dependencies and tooling
└── README.md             # This file
```

## Getting Started

### Prerequisites

- Python 3.12+
- Docker
- Azure CLI
- Azure subscription

### Local Development

1. **Clone the repository**

```bash
git clone https://github.com/nptakudo/thinh-llm.git
cd thinh-llm
```

2. **Set up Python environment**

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"
```

3. **Configure environment variables**

```bash
cp .env.example .env
# Edit .env with your Azure credentials
```

4. **Run the application**

```bash
cd app
uvicorn src.main:app --reload
```

The API will be available at `http://localhost:8000`

5. **Run tests**

```bash
pytest app/tests/ -v
```

### Docker

```bash
# Build the image
docker build -t chatbot-api .

# Run the container
docker run -p 8000:8000 --env-file .env chatbot-api
```

## Deployment

### Infrastructure Deployment

See [infra/README.md](infra/README.md) for detailed infrastructure deployment instructions.

Quick start:

```bash
# Deploy to dev
az deployment sub create \
  --location southeastasia \
  --template-file infra/main.bicep \
  --parameters infra/params/dev.json
```

### Application Deployment

Deployments are automated via GitHub Actions:

- **Dev**: Auto-deploy on merge to `main`
- **Prod**: Manual approval required via GitHub Actions

See [docs/runbooks/deployment.md](docs/runbooks/deployment.md) for detailed procedures.

## API Documentation

Once the application is running, visit:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Key Endpoints

- `GET /health` - Health check
- `POST /api/v1/chat` - Send a chat message
- `GET /api/v1/sessions/{session_id}/history` - Get chat history

## Development

### Code Quality

```bash
# Run linter
ruff check app/

# Run formatter
ruff format app/

# Run type checker
mypy app/src/
```

### Testing

```bash
# Run all tests
pytest app/tests/

# Run with coverage
pytest app/tests/ --cov=app/src --cov-report=html
```

## Observability

### Monitoring

- **Dashboard**: Azure Monitor Workbook "Chatbot Operations"
- **Logs**: Log Analytics Workspace
- **Traces**: Application Insights
- **Alerts**: Configured for error rates, latency, and costs

See [docs/observability/dashboard_spec.md](docs/observability/dashboard_spec.md) for complete specifications.

### Structured Logging

All logs are output in JSON format with the following fields:
- `request_id`: Unique request identifier
- `session_id`: User session identifier
- `user_region`: User's geographic region
- `latency_ms`: Request latency
- `tokens_in`: Input tokens (OpenAI)
- `tokens_out`: Output tokens (OpenAI)

## Cost Management

Estimated monthly cost: **~$150** (at projected load)

- Dev environment: ~$50/month
- Prod environment: ~$100/month

Budget alerts configured at 80% and 95% thresholds.

## Security

- Secrets stored in Azure Key Vault
- RBAC-based access control
- Network isolation via Virtual Networks
- Automatic secret rotation (recommended quarterly)
- Soft delete enabled on Key Vault

## Contributing

1. Create a feature branch from `main`
2. Make your changes
3. Ensure tests pass and code is formatted
4. Submit a pull request
5. Wait for CI checks and review

## Support

- **Issues**: Use GitHub Issues for bug reports and feature requests
- **Documentation**: See `docs/` directory
- **Runbooks**: See `docs/runbooks/` for operational procedures

## License

[Your License Here]

## Team

- Engineer A: Infrastructure & Observability
- Engineer B: CI/CD & Application Development

## Roadmap

### Week 1-2 (Current)
- [x] Infrastructure as Code setup
- [x] CI/CD pipeline implementation
- [x] Basic FastAPI application
- [x] Observability framework

### Week 3-4 (Next)
- [ ] LangGraph integration
- [ ] Knowledge base ingestion
- [ ] Session management with Redis
- [ ] Private Endpoints setup

### Future
- [ ] Multi-region deployment
- [ ] Advanced analytics
- [ ] A/B testing framework
- [ ] Performance optimization

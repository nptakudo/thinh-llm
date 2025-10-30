# Customer Support Chatbot MVP

A LangGraph-powered customer support chatbot deployed on Azure Container Apps, designed for Singapore and Dubai markets.

## 🚀 Quick Start

### Local Development

```bash
# Clone repository
git clone <repository-url>
cd customer-support-chatbot

# Set up Python environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Configure environment
cp .env.example .env
# Edit .env with your credentials

# Run the application
uvicorn app.src.main:app --reload

# Run tests
pytest
```

Visit: http://localhost:8000

### Azure Deployment

```bash
# Login to Azure
az login

# Deploy infrastructure
az deployment sub create \
  --location southeastasia \
  --template-file infra/main.bicep \
  --parameters infra/params/dev.json

# Deploy application (automatic via GitHub Actions on merge to main)
```

## 📋 Features

- ✅ **FastAPI** - Modern, fast API framework with async support
- ✅ **LangGraph** - Stateful conversation flow management
- ✅ **Azure Container Apps** - Serverless container hosting
- ✅ **Application Insights** - Full observability and tracing
- ✅ **PostgreSQL** - Persistent session and metadata storage
- ✅ **Azure Blob Storage** - Knowledge base document storage
- ✅ **Structured Logging** - JSON logs with full context
- ✅ **CI/CD** - Automated testing and deployment via GitHub Actions
- ✅ **Infrastructure as Code** - Bicep templates for Azure resources

## 🏗️ Architecture

```
User → Azure Container Apps → LangGraph Engine → OpenAI API
                           ↓
                    PostgreSQL + Blob Storage
                           ↓
                  Application Insights (Observability)
```

See [ARCHITECTURE.md](docs/ARCHITECTURE.md) for detailed architecture documentation.

## 📁 Project Structure

```
.
├── app/
│   ├── src/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration management
│   │   ├── logging_config.py    # Structured logging setup
│   │   ├── routers/
│   │   │   ├── chat.py          # Chat endpoints
│   │   │   └── health.py        # Health check endpoints
│   │   └── graph/
│   │       └── chatbot.py       # LangGraph chatbot implementation
│   └── tests/
│       ├── test_main.py         # Unit tests
│       ├── test_chat.py         # Chat endpoint tests
│       └── smoke/               # Smoke tests for deployments
├── infra/
│   ├── main.bicep               # Main Bicep template
│   ├── modules/
│   │   └── core.bicep           # Core infrastructure resources
│   └── params/
│       ├── dev.json             # Dev environment parameters
│       └── prod.json            # Prod environment parameters
├── .github/
│   └── workflows/
│       ├── ci.yml               # CI pipeline (lint, test, build)
│       ├── deploy.yml           # Deployment pipeline
│       └── infra-deploy.yml     # Infrastructure deployment
├── docs/
│   ├── ARCHITECTURE.md          # Architecture documentation
│   ├── SETUP.md                 # Setup guide
│   └── runbooks/
│       └── deployment.md        # Deployment runbook
├── pyproject.toml               # Python dependencies and config
├── Dockerfile                   # Multi-stage Docker build
└── README.md                    # This file
```

## 🛠️ Technology Stack

### Backend
- **Python 3.12** - Core language
- **FastAPI** - API framework
- **LangGraph** - Conversation workflow engine
- **LangChain** - LLM orchestration
- **OpenAI API** - Language model
- **Pydantic** - Data validation
- **structlog** - Structured logging

### Infrastructure
- **Azure Container Apps** - Serverless containers
- **Azure Container Registry** - Docker image registry
- **Azure Database for PostgreSQL** - Relational database
- **Azure Blob Storage** - Object storage
- **Azure Key Vault** - Secrets management
- **Azure Application Insights** - Observability
- **Azure Monitor** - Monitoring and alerts

### DevOps
- **GitHub Actions** - CI/CD pipelines
- **Azure Bicep** - Infrastructure as Code
- **Docker** - Containerization
- **pytest** - Testing framework
- **ruff** - Python linter
- **mypy** - Type checking

## 📖 Documentation

- [Setup Guide](docs/SETUP.md) - Detailed setup instructions
- [Architecture Overview](docs/ARCHITECTURE.md) - System architecture and design
- [Deployment Runbook](docs/runbooks/deployment.md) - Deployment procedures

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app/src --cov-report=html

# Run specific test suite
pytest app/tests/test_chat.py -v

# Run smoke tests against live deployment
API_BASE_URL=https://your-app.azurecontainerapps.io pytest app/tests/smoke -v
```

## 🚢 Deployment

### Automatic Deployment (Recommended)

1. Create a pull request with your changes
2. Wait for CI checks to pass
3. Get code review approval
4. Merge to `main` - automatically deploys to **dev**
5. Manually trigger deployment to **prod** via GitHub Actions

### Manual Deployment

```bash
# Build and push image
docker build -t acrsharedchatbot.azurecr.io/chatbot:latest .
docker push acrsharedchatbot.azurecr.io/chatbot:latest

# Update Container App
az containerapp update \
  --name aca-dev-support-chatbot \
  --resource-group rg-dev-chatbot-core \
  --image acrsharedchatbot.azurecr.io/chatbot:latest
```

See [Deployment Runbook](docs/runbooks/deployment.md) for detailed procedures.

## 🔒 Security

- **Secrets Management**: Azure Key Vault with RBAC
- **Network Security**: Virtual Network with subnet isolation
- **Authentication**: Managed Identity for Azure services
- **Encryption**: TLS 1.2+ in transit, Azure encryption at rest
- **Audit Logging**: All secret access and changes logged

## 📊 Monitoring

### Key Metrics
- Request throughput and latency (Application Insights)
- Error rates and types (Application Insights)
- Container resource usage (Azure Monitor)
- OpenAI token usage and costs (Custom metrics)
- Database performance (PostgreSQL insights)

### Dashboards
- **Chatbot Ops Workbook** - Service health, LangGraph metrics, traffic analysis
- **Azure Monitor** - Infrastructure metrics and alerts

### Alerts
- Error rate > 5% for 5 minutes
- p95 latency > 3s for 10 minutes
- Container CPU > 80% for 15 minutes
- Monthly cost > 80% of budget

## 💰 Cost Optimization

- **Container Apps**: Scale to zero in dev, right-sized replicas in prod
- **Storage**: Lifecycle policies for blob tier management
- **Database**: B2s SKU with auto-scaling storage
- **Monitoring**: 30-day log retention with budget alerts

**Estimated Monthly Cost**: $75-105 (excluding OpenAI API usage)

## 🤝 Contributing

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Make your changes and add tests
3. Run linting and tests: `ruff check app/ && pytest`
4. Commit your changes: `git commit -m "feat: your feature"`
5. Push to the branch: `git push origin feature/your-feature`
6. Create a pull request

## 📝 License

[Add your license here]

## 👥 Team

- DevOps Lead: [Name]
- Backend Engineer: [Name]
- Contact: team@example.com

## 🔗 Links

- [Azure Portal](https://portal.azure.com)
- [GitHub Actions](../../actions)
- [Linear Project](https://linear.app/your-workspace)
- [Application Insights Dashboard](https://portal.azure.com/#@your-tenant/resource/subscriptions/.../providers/microsoft.insights/components/appi-dev-chatbot)

## 📅 Roadmap

### ✅ Phase 1: Foundations (Weeks 1-2)
- Infrastructure provisioning
- CI/CD pipeline setup
- Baseline observability
- Hello-world deployment

### 🔲 Phase 2: Core Chatbot (Weeks 3-4)
- LangGraph implementation
- Knowledge base integration
- Session management
- Basic intent handling

### 🔲 Phase 3: Production Ready (Weeks 5-6)
- Advanced monitoring and alerting
- Performance optimization
- Security hardening
- Load testing

### 🔲 Phase 4: Enhancement (Weeks 7-8)
- Multi-region deployment
- Advanced analytics
- A/B testing framework
- WebSocket support

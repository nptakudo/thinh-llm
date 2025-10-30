# Setup Guide

This guide will help you set up the Customer Support Chatbot MVP for local development and Azure deployment.

## Table of Contents

1. [Local Development Setup](#local-development-setup)
2. [Azure Setup](#azure-setup)
3. [GitHub Actions Setup](#github-actions-setup)
4. [Configuration](#configuration)

## Local Development Setup

### Prerequisites

- Python 3.12 or higher
- Docker and Docker Compose
- PostgreSQL 15 (or use Docker)
- Azure CLI
- Git

### 1. Clone the Repository

```bash
git clone <repository-url>
cd customer-support-chatbot
```

### 2. Set Up Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"
```

### 3. Configure Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your configuration
# Required variables:
# - OPENAI_API_KEY
# - DATABASE_URL
# - APPLICATIONINSIGHTS_CONNECTION_STRING (optional for local dev)
```

### 4. Set Up Local Database

**Option A: Using Docker**

```bash
docker run -d \
  --name chatbot-postgres \
  -e POSTGRES_DB=chatbot_dev \
  -e POSTGRES_USER=chatbotadmin \
  -e POSTGRES_PASSWORD=localdev123 \
  -p 5432:5432 \
  postgres:15
```

**Option B: Local PostgreSQL Installation**

```bash
# Create database
createdb chatbot_dev

# Update DATABASE_URL in .env
DATABASE_URL=postgresql://username:password@localhost:5432/chatbot_dev
```

### 5. Run Database Migrations

```bash
# TODO: Add Alembic migration commands when implemented
# alembic upgrade head
```

### 6. Run the Application

```bash
# Run with hot reload
uvicorn app.src.main:app --reload --host 0.0.0.0 --port 8000

# Or use the Python module directly
python -m app.src.main
```

Visit: http://localhost:8000

### 7. Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app/src --cov-report=html

# Run specific test file
pytest app/tests/test_chat.py -v

# Run smoke tests (requires running application)
API_BASE_URL=http://localhost:8000 pytest app/tests/smoke -v
```

### 8. Code Quality Checks

```bash
# Run linter
ruff check app/

# Auto-fix linting issues
ruff check app/ --fix

# Run type checker
mypy app/src

# Format code
black app/

# Sort imports
isort app/
```

## Azure Setup

### 1. Install Azure CLI

```bash
# On Linux/Mac
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash

# On Windows
# Download from: https://aka.ms/installazurecliwindows
```

### 2. Login to Azure

```bash
az login

# Set subscription
az account set --subscription <subscription-id>
```

### 3. Create Service Principal for CI/CD

```bash
# Create service principal with Contributor role
az ad sp create-for-rbac \
  --name "chatbot-cicd" \
  --role Contributor \
  --scopes /subscriptions/<subscription-id> \
  --sdk-auth

# Save the output - you'll need it for GitHub secrets
```

### 4. Deploy Infrastructure

**Development Environment:**

```bash
# Run what-if analysis first
az deployment sub what-if \
  --location southeastasia \
  --template-file infra/main.bicep \
  --parameters infra/params/dev.json

# Deploy
az deployment sub create \
  --location southeastasia \
  --template-file infra/main.bicep \
  --parameters infra/params/dev.json \
  --name chatbot-dev-initial
```

**Production Environment:**

```bash
# Deploy to prod (after successful dev deployment and testing)
az deployment sub create \
  --location southeastasia \
  --template-file infra/main.bicep \
  --parameters infra/params/prod.json \
  --name chatbot-prod-initial
```

### 5. Configure Secrets in Key Vault

```bash
# Set OpenAI API key
az keyvault secret set \
  --vault-name kv-dev-chatbot \
  --name openai-api-key \
  --value "<your-openai-api-key>"

# Set database credentials
az keyvault secret set \
  --vault-name kv-dev-chatbot \
  --name database-password \
  --value "<secure-password>"
```

### 6. Update Container App Configuration

```bash
# Add secret references to Container App
az containerapp update \
  --name aca-dev-support-chatbot \
  --resource-group rg-dev-chatbot-core \
  --set-env-vars \
    OPENAI_API_KEY=secretref:openai-api-key \
    DATABASE_URL=secretref:database-url

# Configure secrets from Key Vault
az containerapp secret set \
  --name aca-dev-support-chatbot \
  --resource-group rg-dev-chatbot-core \
  --secrets \
    openai-api-key=keyvaultref:<key-vault-secret-uri>,identityref:<managed-identity-id>
```

## GitHub Actions Setup

### 1. Configure GitHub Secrets

Navigate to your GitHub repository → Settings → Secrets and variables → Actions

Add the following repository secrets:

| Secret Name | Value | Description |
|------------|-------|-------------|
| `AZURE_CLIENT_ID` | From service principal output | Azure AD app client ID |
| `AZURE_TENANT_ID` | From service principal output | Azure AD tenant ID |
| `AZURE_SUBSCRIPTION_ID` | Your subscription ID | Azure subscription ID |

### 2. Configure Environments

Create two environments in GitHub:
- `dev` - Development environment
- `prod` - Production environment (with protection rules)

**For Production:**
1. Go to Settings → Environments → prod
2. Enable "Required reviewers" 
3. Add team members who can approve prod deployments
4. Enable "Wait timer" if you want a delay before deployment

### 3. Enable GitHub Actions

1. Go to Settings → Actions → General
2. Set "Actions permissions" to allow workflows
3. Enable "Allow GitHub Actions to create and approve pull requests"

### 4. Test CI/CD Pipeline

```bash
# Create a test branch
git checkout -b test-cicd

# Make a small change
echo "# Test" >> README.md

# Commit and push
git add README.md
git commit -m "test: CI/CD pipeline"
git push -u origin test-cicd

# Create PR and verify CI workflow runs
# After merging, verify deploy workflow runs
```

## Configuration

### Application Configuration

Edit `app/src/config.py` or use environment variables:

```python
# Core settings
ENVIRONMENT=dev
LOG_LEVEL=INFO
LOG_FORMAT=json

# Azure services
APPLICATIONINSIGHTS_CONNECTION_STRING=<connection-string>

# Database
DATABASE_URL=postgresql://user:pass@host:5432/db

# OpenAI
OPENAI_API_KEY=<your-key>
OPENAI_MODEL=gpt-4
OPENAI_TEMPERATURE=0.7

# LangGraph
MAX_ITERATIONS=10
```

### Infrastructure Configuration

Edit parameter files in `infra/params/`:

- `dev.json` - Development environment settings
- `prod.json` - Production environment settings

### Monitoring Configuration

**Application Insights:**
- Automatically configured via Bicep deployment
- Connection string injected as environment variable

**Log Analytics:**
- Centralized logging from Container Apps
- Query logs: `ContainerAppConsoleLogs_CL | where ContainerAppName_s == "aca-dev-support-chatbot"`

**Alerts:**
Configure in Azure Portal → Monitor → Alerts or via Bicep templates

## Troubleshooting

### Local Development Issues

**Import errors:**
```bash
# Ensure you're in the virtual environment
pip install -e ".[dev]"
```

**Database connection errors:**
```bash
# Verify PostgreSQL is running
docker ps | grep postgres

# Test connection
psql postgresql://chatbotadmin:localdev123@localhost:5432/chatbot_dev
```

**Port already in use:**
```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>
```

### Azure Deployment Issues

**Bicep validation errors:**
```bash
# Validate Bicep template
az bicep build --file infra/main.bicep
```

**Permission denied:**
- Verify service principal has Contributor role
- Check Azure subscription is active

**Container App not starting:**
- Check logs: `az containerapp logs show ...`
- Verify environment variables are set correctly
- Check Application Insights for errors

## Next Steps

1. ✅ Complete local development setup
2. ✅ Deploy infrastructure to Azure
3. ✅ Configure GitHub Actions
4. 🔲 Implement LangGraph chatbot logic
5. 🔲 Add knowledge base ingestion
6. 🔲 Set up monitoring dashboards
7. 🔲 Configure production alerts
8. 🔲 Load test the application

## Additional Resources

- [Azure Container Apps Documentation](https://learn.microsoft.com/en-us/azure/container-apps/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)

# Getting Started

Welcome to the Customer Support Chatbot MVP project! This guide will help you set up your development environment and get started with the codebase.

## Table of Contents
- [Prerequisites](#prerequisites)
- [Local Development Setup](#local-development-setup)
- [Project Structure](#project-structure)
- [Running the Application](#running-the-application)
- [Running Tests](#running-tests)
- [Development Workflow](#development-workflow)

## Prerequisites

### Required Software
- **Python 3.12+**: [Download](https://www.python.org/downloads/)
- **Docker Desktop**: [Download](https://www.docker.com/products/docker-desktop/)
- **Azure CLI**: [Installation guide](https://learn.microsoft.com/en-us/cli/azure/install-azure-cli)
- **Git**: [Download](https://git-scm.com/downloads)

### Optional Tools
- **VS Code**: Recommended IDE with Python and Docker extensions
- **Postman** or **httpie**: For API testing
- **Azure Storage Explorer**: For working with Azure Blob Storage

## Local Development Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-org/customer-support-chatbot.git
cd customer-support-chatbot
```

### 2. Create Python Virtual Environment

```bash
# Create virtual environment
python3.12 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
# Install application and development dependencies
pip install --upgrade pip
pip install -e ".[dev]"
```

### 4. Configure Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your configuration
# Required variables:
# - OPENAI_API_KEY: Your OpenAI API key
# - DATABASE_URL: PostgreSQL connection string (use local for dev)
# - APPLICATIONINSIGHTS_CONNECTION_STRING: (optional for local dev)
```

### 5. Set Up Local Database (Optional)

If you want to run PostgreSQL locally:

```bash
# Using Docker
docker run -d \
  --name chatbot-postgres \
  -e POSTGRES_DB=chatbot_dev \
  -e POSTGRES_USER=chatbotadmin \
  -e POSTGRES_PASSWORD=localdevpassword \
  -p 5432:5432 \
  postgres:15

# Update .env
echo "DATABASE_URL=postgresql://chatbotadmin:localdevpassword@localhost:5432/chatbot_dev" >> .env
```

## Project Structure

```
customer-support-chatbot/
├── app/
│   ├── src/
│   │   ├── main.py              # FastAPI application entry point
│   │   ├── config.py            # Configuration management
│   │   ├── logging_config.py    # Structured logging setup
│   │   ├── routers/
│   │   │   ├── chat.py          # Chat endpoints
│   │   │   └── health.py        # Health check endpoints
│   │   └── graph/
│   │       ├── chatbot.py       # LangGraph chatbot implementation
│   │       └── __init__.py
│   └── tests/
│       ├── test_main.py         # Main application tests
│       ├── test_chat.py         # Chat endpoint tests
│       └── smoke/
│           └── test_smoke.py    # Smoke tests for deployment
├── infra/
│   ├── main.bicep               # Main Bicep template
│   ├── modules/
│   │   └── core.bicep           # Core infrastructure resources
│   └── params/
│       ├── dev.json             # Dev environment parameters
│       └── prod.json            # Prod environment parameters
├── .github/
│   └── workflows/
│       ├── ci.yml               # CI pipeline
│       ├── deploy.yml           # Deployment pipeline
│       └── infra-deploy.yml     # Infrastructure deployment
├── docs/
│   ├── GETTING_STARTED.md       # This file
│   └── runbooks/
│       └── deployment.md        # Deployment runbook
├── pyproject.toml               # Python project configuration
├── Dockerfile                   # Docker image definition
├── .env.example                 # Example environment variables
└── README.md                    # Project overview
```

## Running the Application

### Local Development Mode

```bash
# Run with hot reload
uvicorn app.src.main:app --reload --port 8000

# Or using Python module
python -m app.src.main
```

The API will be available at:
- **API Base URL**: http://localhost:8000
- **API Docs (Swagger)**: http://localhost:8000/docs
- **API Docs (ReDoc)**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/api/v1/health

### Using Docker

```bash
# Build Docker image
docker build -t chatbot:local .

# Run container
docker run -p 8000:8000 \
  --env-file .env \
  chatbot:local
```

### Test the API

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Chat endpoint
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello, I need help with my order",
    "user_region": "singapore"
  }'
```

## Running Tests

### Unit Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app/src --cov-report=html

# Run specific test file
pytest app/tests/test_chat.py

# Run with verbose output
pytest -v
```

### Linting and Type Checking

```bash
# Run Ruff linter
ruff check app/

# Auto-fix issues
ruff check app/ --fix

# Run type checker
mypy app/src
```

### Smoke Tests

```bash
# Make sure the app is running locally first
export API_BASE_URL=http://localhost:8000
pytest app/tests/smoke -v
```

## Development Workflow

### 1. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
```

### 2. Make Changes

- Write code following project conventions
- Add tests for new functionality
- Update documentation as needed

### 3. Run Tests Locally

```bash
# Run linter
ruff check app/

# Run type checker
mypy app/src

# Run tests
pytest
```

### 4. Commit Changes

```bash
git add .
git commit -m "feat: add new feature"
```

Follow [Conventional Commits](https://www.conventionalcommits.org/) format:
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `refactor:` - Code refactoring
- `test:` - Test changes
- `chore:` - Build/tooling changes

### 5. Push and Create Pull Request

```bash
git push origin feature/your-feature-name
```

Then create a PR on GitHub. The CI pipeline will automatically:
- Run linters and type checkers
- Run unit tests
- Build Docker image
- Run smoke tests

### 6. Code Review and Merge

- Request review from team members
- Address feedback
- Once approved, merge to `main`
- Deployment to dev happens automatically

## Common Tasks

### Adding New Dependencies

```bash
# Edit pyproject.toml to add dependency
# Then install
pip install -e ".[dev]"
```

### Database Migrations

```bash
# Create new migration (when DB schema support is added)
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### Viewing Logs

```bash
# Local development - logs go to stdout
# Check the terminal where uvicorn is running

# Container logs (if using Docker)
docker logs chatbot-container-name --follow
```

### Debugging

```bash
# Use Python debugger
import pdb; pdb.set_trace()

# Or use VS Code debugger
# Add breakpoints in VS Code and press F5
```

## Troubleshooting

### Import Errors

```bash
# Make sure you're in the virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -e ".[dev]"
```

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or use a different port
uvicorn app.src.main:app --port 8001
```

### Database Connection Issues

- Verify PostgreSQL is running: `docker ps`
- Check connection string in `.env`
- Test connection: `psql $DATABASE_URL`

## Next Steps

- Read the [Architecture Overview](./ARCHITECTURE.md)
- Review the [Deployment Runbook](./runbooks/deployment.md)
- Check out the [API Documentation](http://localhost:8000/docs)
- Join the team Slack channel for questions

## Getting Help

- **Documentation**: Check `docs/` folder
- **Issues**: Create a GitHub issue
- **Slack**: #chatbot-dev channel
- **Team Lead**: [Contact info]

Happy coding! 🚀

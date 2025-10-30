# Deployment Runbook

This runbook outlines the procedures for deploying the Customer Support Chatbot MVP to Azure Container Apps.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Initial Infrastructure Setup](#initial-infrastructure-setup)
3. [Application Deployment](#application-deployment)
4. [Rollback Procedures](#rollback-procedures)
5. [Post-Deployment Verification](#post-deployment-verification)
6. [Troubleshooting](#troubleshooting)

## Prerequisites

### Required Access

- Azure subscription with Contributor role on target resource groups
- GitHub repository access with Actions permissions
- Azure CLI installed locally (for manual deployments)
- Bicep CLI installed

### Required Secrets

Configure the following secrets in GitHub repository settings:

- `AZURE_CLIENT_ID` - Service principal client ID
- `AZURE_TENANT_ID` - Azure AD tenant ID
- `AZURE_SUBSCRIPTION_ID` - Azure subscription ID

## Initial Infrastructure Setup

### 1. Create Resource Groups

```bash
# Development environment
az group create \
  --name rg-dev-chatbot-core \
  --location southeastasia

# Production environment
az group create \
  --name rg-prod-chatbot-core \
  --location southeastasia
```

### 2. Deploy Infrastructure (What-If Analysis)

Before deploying, always run a what-if analysis:

```bash
az deployment sub what-if \
  --location southeastasia \
  --template-file infra/main.bicep \
  --parameters infra/params/dev.json
```

**Via GitHub Actions:**
1. Navigate to Actions → Infrastructure Deployment
2. Select "Run workflow"
3. Choose environment: `dev` or `prod`
4. Choose action: `what-if`
5. Review the output

### 3. Deploy Infrastructure

**Via GitHub Actions (Recommended):**
1. Navigate to Actions → Infrastructure Deployment
2. Select "Run workflow"
3. Choose environment: `dev` or `prod`
4. Choose action: `deploy`
5. Approve the deployment (for prod)
6. Monitor the workflow logs

**Via Azure CLI:**

```bash
az deployment sub create \
  --location southeastasia \
  --template-file infra/main.bicep \
  --parameters infra/params/dev.json \
  --name "chatbot-dev-$(date +%Y%m%d-%H%M%S)"
```

### 4. Post-Infrastructure Configuration

After infrastructure deployment, configure secrets:

```bash
# Set OpenAI API key
az keyvault secret set \
  --vault-name kv-dev-chatbot \
  --name openai-api-key \
  --value "YOUR_OPENAI_KEY"

# Set database password
az keyvault secret set \
  --vault-name kv-dev-chatbot \
  --name postgres-password \
  --value "YOUR_SECURE_PASSWORD"

# Update database connection string
az keyvault secret set \
  --vault-name kv-dev-chatbot \
  --name database-url \
  --value "postgresql://chatbotadmin:PASSWORD@pgdevchatbotflex.postgres.database.azure.com/chatbot_dev"
```

## Application Deployment

### Automatic Deployment (Main Branch)

Merging to `main` automatically triggers deployment to **dev** environment:

1. Create a pull request with your changes
2. Wait for CI checks to pass (linting, tests, smoke tests)
3. Get approval from code owners
4. Merge the PR
5. Monitor the automatic deployment workflow

### Manual Deployment

**Via GitHub Actions:**
1. Navigate to Actions → Deploy to Azure Container Apps
2. Select "Run workflow"
3. Choose environment: `dev` or `prod`
4. Monitor the workflow logs

**Via Azure CLI:**

```bash
# Login to ACR
az acr login --name acrsharedchatbot

# Build and push image
docker build -t acrsharedchatbot.azurecr.io/chatbot:$(git rev-parse --short HEAD) .
docker push acrsharedchatbot.azurecr.io/chatbot:$(git rev-parse --short HEAD)

# Update Container App
az containerapp update \
  --name aca-dev-support-chatbot \
  --resource-group rg-dev-chatbot-core \
  --image acrsharedchatbot.azurecr.io/chatbot:$(git rev-parse --short HEAD)
```

## Rollback Procedures

### Quick Rollback to Previous Image

```bash
# List recent revisions
az containerapp revision list \
  --name aca-dev-support-chatbot \
  --resource-group rg-dev-chatbot-core \
  --query "[].{Name:name, Active:properties.active, Created:properties.createdTime}" \
  --output table

# Activate previous revision
az containerapp revision activate \
  --name aca-dev-support-chatbot \
  --resource-group rg-dev-chatbot-core \
  --revision <PREVIOUS_REVISION_NAME>

# Deactivate current revision
az containerapp revision deactivate \
  --name aca-dev-support-chatbot \
  --resource-group rg-dev-chatbot-core \
  --revision <CURRENT_REVISION_NAME>
```

### Rollback via GitHub Actions

1. Navigate to Actions → Deploy to Azure Container Apps
2. Find the last successful deployment
3. Re-run that workflow job

### Emergency Rollback

If immediate rollback is needed:

```bash
# Scale down to zero
az containerapp update \
  --name aca-prod-support-chatbot \
  --resource-group rg-prod-chatbot-core \
  --min-replicas 0 \
  --max-replicas 0

# Investigate and fix
# ...

# Scale back up
az containerapp update \
  --name aca-prod-support-chatbot \
  --resource-group rg-prod-chatbot-core \
  --min-replicas 1 \
  --max-replicas 4
```

## Post-Deployment Verification

### 1. Health Check

```bash
# Get Container App URL
FQDN=$(az containerapp show \
  --name aca-dev-support-chatbot \
  --resource-group rg-dev-chatbot-core \
  --query properties.configuration.ingress.fqdn \
  --output tsv)

# Check health
curl https://$FQDN/api/v1/health
```

### 2. Verify Logs

```bash
# Stream logs
az containerapp logs show \
  --name aca-dev-support-chatbot \
  --resource-group rg-dev-chatbot-core \
  --follow

# Check for errors
az containerapp logs show \
  --name aca-dev-support-chatbot \
  --resource-group rg-dev-chatbot-core \
  --tail 100 | grep -i error
```

### 3. Test Chat Endpoint

```bash
curl -X POST https://$FQDN/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello, I need help with my order",
    "user_region": "singapore"
  }'
```

### 4. Monitor Application Insights

1. Navigate to Azure Portal → Application Insights
2. Check Live Metrics for real-time monitoring
3. Review Performance for response times
4. Check Failures for any errors

## Troubleshooting

### Container App Not Starting

**Check logs:**
```bash
az containerapp logs show \
  --name aca-dev-support-chatbot \
  --resource-group rg-dev-chatbot-core \
  --tail 100
```

**Common issues:**
- Missing environment variables
- Invalid Application Insights connection string
- Database connection issues

### High Error Rate

1. Check Application Insights for error details
2. Review recent deployments
3. Check external dependencies (OpenAI, database)
4. Consider rollback if issue persists

### Database Connection Issues

```bash
# Test database connectivity from Container App
az containerapp exec \
  --name aca-dev-support-chatbot \
  --resource-group rg-dev-chatbot-core \
  --command "pg_isready -h pgdevchatbotflex.postgres.database.azure.com"
```

### Image Pull Failures

**Verify ACR credentials:**
```bash
# Check if Container App has access to ACR
az containerapp show \
  --name aca-dev-support-chatbot \
  --resource-group rg-dev-chatbot-core \
  --query properties.configuration.registries
```

### Scaling Issues

**Check current replicas:**
```bash
az containerapp show \
  --name aca-dev-support-chatbot \
  --resource-group rg-dev-chatbot-core \
  --query properties.template.scale
```

**Manually scale:**
```bash
az containerapp update \
  --name aca-dev-support-chatbot \
  --resource-group rg-dev-chatbot-core \
  --min-replicas 2 \
  --max-replicas 6
```

## Emergency Contacts

- **DevOps Lead:** [Contact Info]
- **Azure Support:** [Support Plan Details]
- **On-Call Engineer:** [Rotation Schedule]

## Change Log

| Date | Change | Author |
|------|--------|--------|
| 2025-10-30 | Initial deployment runbook | Team |

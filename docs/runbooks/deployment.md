# Deployment Runbook

## Overview
This runbook provides step-by-step instructions for deploying the Customer Support Chatbot MVP to Azure.

## Prerequisites

1. Azure subscription with appropriate permissions
2. Azure CLI installed and configured
3. GitHub repository access
4. Required secrets configured in GitHub:
   - `AZURE_CLIENT_ID`
   - `AZURE_TENANT_ID`
   - `AZURE_SUBSCRIPTION_ID`
   - `APPLICATIONINSIGHTS_CONNECTION_STRING`

## Infrastructure Deployment

### Initial Setup

1. **Bootstrap Resource Groups (Manual - First Time Only)**

```bash
# Create dev resource group
az group create --name rg-dev-chatbot-core --location "southeastasia"

# Create prod resource group
az group create --name rg-prod-chatbot-core --location "southeastasia"
```

2. **Deploy Infrastructure via GitHub Actions**

   - Navigate to: `Actions` → `Deploy Infrastructure`
   - Click `Run workflow`
   - Select environment: `dev` or `prod`
   - Select action: `what-if` (preview changes) or `deploy`
   - Click `Run workflow`

3. **Verify Infrastructure Deployment**

```bash
# List resources in the resource group
az resource list --resource-group rg-dev-chatbot-core --output table

# Verify Container Apps Environment
az containerapp env list --resource-group rg-dev-chatbot-core --output table

# Verify ACR
az acr list --resource-group rg-dev-chatbot-core --output table
```

### Manual Infrastructure Deployment (Alternative)

If you prefer to deploy from your local machine:

```bash
# Preview changes
az deployment sub what-if \
  --location southeastasia \
  --template-file infra/main.bicep \
  --parameters infra/params/dev.json

# Deploy
az deployment sub create \
  --location southeastasia \
  --template-file infra/main.bicep \
  --parameters infra/params/dev.json \
  --name "chatbot-dev-$(date +%Y%m%d-%H%M%S)"
```

## Application Deployment

### Automatic Deployment (CI/CD)

**Dev Environment:**
- Automatic deployment on merge to `main` branch
- No manual approval required

**Prod Environment:**
1. Navigate to: `Actions` → `Deploy to Azure`
2. Click `Run workflow`
3. Select environment: `prod`
4. Click `Run workflow`
5. Wait for approval (if configured)
6. Monitor deployment progress

### Manual Deployment

```bash
# Set environment variables
export ENV=dev
export IMAGE_TAG=$(git rev-parse --short HEAD)

# Login to Azure
az login

# Login to ACR
az acr login --name acrsharedchatbot

# Build and push image
docker build -t acrsharedchatbot.azurecr.io/chatbot:${IMAGE_TAG} .
docker push acrsharedchatbot.azurecr.io/chatbot:${IMAGE_TAG}

# Update Container App
az containerapp update \
  --name aca-${ENV}-support-chatbot \
  --resource-group rg-${ENV}-chatbot-core \
  --image acrsharedchatbot.azurecr.io/chatbot:${IMAGE_TAG}
```

## Rollback Procedures

### Rollback to Previous Version

1. **Identify Previous Image Tag**

```bash
# List recent images in ACR
az acr repository show-tags \
  --name acrsharedchatbot \
  --repository chatbot \
  --orderby time_desc \
  --output table
```

2. **Deploy Previous Image**

```bash
export ENV=dev
export PREVIOUS_TAG=<previous-tag>

az containerapp update \
  --name aca-${ENV}-support-chatbot \
  --resource-group rg-${ENV}-chatbot-core \
  --image acrsharedchatbot.azurecr.io/chatbot:${PREVIOUS_TAG}
```

3. **Verify Rollback**

```bash
# Check current revision
az containerapp revision list \
  --name aca-${ENV}-support-chatbot \
  --resource-group rg-${ENV}-chatbot-core \
  --output table

# Test health endpoint
FQDN=$(az containerapp show \
  --name aca-${ENV}-support-chatbot \
  --resource-group rg-${ENV}-chatbot-core \
  --query properties.configuration.ingress.fqdn -o tsv)

curl https://${FQDN}/health
```

### Emergency Rollback (Traffic Split)

If immediate rollback is needed:

```bash
# List active revisions
az containerapp revision list \
  --name aca-${ENV}-support-chatbot \
  --resource-group rg-${ENV}-chatbot-core

# Split traffic (e.g., 100% to previous revision)
az containerapp ingress traffic set \
  --name aca-${ENV}-support-chatbot \
  --resource-group rg-${ENV}-chatbot-core \
  --revision-weight <previous-revision>=100 <current-revision>=0
```

## Post-Deployment Verification

### Health Checks

```bash
# Get application URL
FQDN=$(az containerapp show \
  --name aca-${ENV}-support-chatbot \
  --resource-group rg-${ENV}-chatbot-core \
  --query properties.configuration.ingress.fqdn -o tsv)

# Test endpoints
curl https://${FQDN}/health
curl https://${FQDN}/health/ready
curl https://${FQDN}/health/live

# Test chat endpoint
curl -X POST https://${FQDN}/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "user_region": "singapore"}'
```

### Log Verification

```bash
# View container logs
az containerapp logs show \
  --name aca-${ENV}-support-chatbot \
  --resource-group rg-${ENV}-chatbot-core \
  --tail 100
```

### Metrics Check

1. Navigate to Azure Portal
2. Go to Container Apps → `aca-{env}-support-chatbot`
3. Check:
   - CPU/Memory usage
   - Request count
   - Response times
   - Error rates

## Troubleshooting

### Common Issues

**Issue: Container fails to start**
- Check logs: `az containerapp logs show ...`
- Verify environment variables are set correctly
- Check image exists in ACR

**Issue: Health check failing**
- Verify port 8000 is exposed
- Check application logs for startup errors
- Ensure all dependencies (DB, storage) are accessible

**Issue: High latency**
- Check Container Apps scaling settings
- Verify database connection pool settings
- Review Application Insights metrics

### Getting Help

1. Check application logs in Log Analytics
2. Review Container Apps metrics in Azure Portal
3. Consult Application Insights for distributed tracing
4. Contact DevOps team if infrastructure issues persist

## Maintenance Windows

- **Dev Environment**: No restrictions
- **Prod Environment**: 
  - Preferred: Outside business hours (SGT/GST timezone)
  - Notify stakeholders 24 hours in advance
  - Have rollback plan ready

## Access Control

Required Azure roles for deployment:
- `AcrPush` - Push images to ACR
- `Contributor` on Container Apps
- `Key Vault Secrets User` - Read secrets for deployment

Contact Azure administrator to request access.

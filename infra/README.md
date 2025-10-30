# Infrastructure as Code

This directory contains Bicep templates for deploying the Customer Support Chatbot MVP to Azure.

## Structure

```
infra/
├── main.bicep              # Main subscription-level deployment
├── modules/
│   └── core.bicep         # Core infrastructure resources
└── params/
    ├── dev.json           # Dev environment parameters
    └── prod.json          # Prod environment parameters
```

## Resources Deployed

### Networking
- Virtual Network with subnets for Container Apps and data services

### Compute
- Azure Container Apps Environment
- Container App (API service)

### Container Registry
- Azure Container Registry (shared across environments)

### Storage
- Storage Account with lifecycle management policies
- Hot tier for active knowledge base documents
- Automatic tiering to Cool after 45 days
- Automatic deletion of scratch files after 7 days

### Database
- Azure Database for PostgreSQL Flexible Server (B2s SKU)
- 7-day backup retention
- Automatic storage growth enabled

### Security
- Azure Key Vault for secrets management
- RBAC-based access control
- Soft delete enabled

### Observability
- Log Analytics Workspace
- Application Insights
- Diagnostic settings for all services

## Deployment

### Prerequisites

- Azure CLI installed
- Appropriate Azure permissions
- Subscription ID ready

### Deploy via Command Line

```bash
# Login to Azure
az login

# Deploy to dev
az deployment sub create \
  --location southeastasia \
  --template-file infra/main.bicep \
  --parameters infra/params/dev.json

# Deploy to prod
az deployment sub create \
  --location southeastasia \
  --template-file infra/main.bicep \
  --parameters infra/params/prod.json
```

### Deploy via GitHub Actions

Use the "Deploy Infrastructure" workflow in the GitHub Actions tab.

## Validation

Preview changes before deployment:

```bash
az deployment sub what-if \
  --location southeastasia \
  --template-file infra/main.bicep \
  --parameters infra/params/dev.json
```

## Outputs

After successful deployment, the following outputs are available:

- `resourceGroupName`: Name of the resource group
- `vnetId`: Virtual Network resource ID
- `acaEnvironmentId`: Container Apps Environment ID
- `acrName`: Container Registry name
- `storageAccountName`: Storage Account name
- `postgresServerName`: PostgreSQL server name
- `keyVaultName`: Key Vault name
- `logAnalyticsWorkspaceId`: Log Analytics Workspace ID

## Cost Estimation

Based on `Azure_Estimate_Self-managed-Tight.md`:

- **Dev Environment**: ~$50/month
- **Prod Environment**: ~$100/month
- **Total**: ~$150/month

Includes:
- Container Apps (B2s equivalent)
- PostgreSQL Flexible Server (B2s)
- Storage Account (Hot tier)
- Container Registry (Basic)
- Log Analytics (Pay-as-you-go)
- Application Insights (Pay-as-you-go)

## Naming Convention

Resources follow this naming pattern:

```
{service}-{env}-{project}
```

Examples:
- `rg-dev-chatbot-core` (Resource Group)
- `aca-dev-support-chatbot` (Container App)
- `acrsharedchatbot` (Container Registry - shared)
- `stdevchatbotdocs` (Storage Account)
- `pgdevchatbotflex` (PostgreSQL Server)
- `kv-dev-chatbot` (Key Vault)
- `log-dev-chatbot` (Log Analytics)

## Security Considerations

1. **Secrets Management**: All sensitive values should be stored in Key Vault
2. **Network Isolation**: Consider Private Endpoints for production
3. **RBAC**: Use managed identities where possible
4. **Soft Delete**: Enabled on Key Vault for disaster recovery
5. **Backup**: PostgreSQL automated backups enabled (7 days)

## Maintenance

### Updating Infrastructure

1. Modify Bicep templates
2. Test with `what-if` command
3. Deploy via GitHub Actions or CLI
4. Verify changes in Azure Portal

### Scaling

- Container Apps: Auto-scales 0-4 replicas based on HTTP concurrency
- PostgreSQL: Can upgrade to higher SKU if needed
- Storage: Automatically grows (no intervention needed)

## Troubleshooting

### Common Issues

**Issue**: Deployment fails with "name already exists"
- Solution: Check if resources exist in a different resource group or subscription

**Issue**: Container App fails to start
- Solution: Check logs in Log Analytics Workspace

**Issue**: Cannot access Key Vault
- Solution: Verify RBAC permissions and managed identity configuration

## Future Enhancements

- [ ] Add Private Endpoints for enhanced security
- [ ] Implement Redis cache for session management
- [ ] Add Azure Front Door for global load balancing
- [ ] Configure geo-replication for Container Registry
- [ ] Add Azure Policy assignments for governance

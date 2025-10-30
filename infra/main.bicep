targetScope = 'subscription'

@description('Environment identifier (dev|prod)')
@allowed(['dev', 'prod'])
param env string

@description('Azure region')
param location string = 'southeastasia'

@description('Resource group name')
param resourceGroupName string = 'rg-${env}-chatbot-core'

// Create resource group
resource rg 'Microsoft.Resources/resourceGroups@2021-04-01' = {
  name: resourceGroupName
  location: location
  tags: {
    Environment: env
    Project: 'Chatbot'
    ManagedBy: 'Bicep'
  }
}

// Deploy core infrastructure
module core 'modules/core.bicep' = {
  name: 'chatbot-${env}-core'
  scope: rg
  params: {
    env: env
    location: location
  }
}

// Outputs
output resourceGroupName string = rg.name
output vnetId string = core.outputs.vnetId
output containerAppsEnvironmentId string = core.outputs.containerAppsEnvironmentId
output acrLoginServer string = core.outputs.acrLoginServer
output keyVaultUri string = core.outputs.keyVaultUri
output logAnalyticsWorkspaceId string = core.outputs.logAnalyticsWorkspaceId

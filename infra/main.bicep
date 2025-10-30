// Main Bicep template for Customer Support Chatbot MVP
targetScope = 'subscription'

@description('Environment identifier (dev|prod)')
@allowed(['dev', 'prod'])
param env string

@description('Azure region')
param location string = 'southeastasia'

@description('Resource group name')
param resourceGroupName string = 'rg-${env}-chatbot-core'

// Create resource group
resource rg 'Microsoft.Resources/resourceGroups@2023-07-01' = {
  name: resourceGroupName
  location: location
  tags: {
    environment: env
    project: 'customer-support-chatbot'
    managedBy: 'bicep'
  }
}

// Deploy core infrastructure module
module core 'modules/core.bicep' = {
  name: 'chatbot-${env}-core-deployment'
  scope: rg
  params: {
    env: env
    location: location
  }
}

output resourceGroupName string = rg.name
output resourceGroupId string = rg.id
output vnetId string = core.outputs.vnetId
output acaEnvironmentId string = core.outputs.acaEnvironmentId
output acrName string = core.outputs.acrName
output storageAccountName string = core.outputs.storageAccountName
output postgresServerName string = core.outputs.postgresServerName
output keyVaultName string = core.outputs.keyVaultName
output logAnalyticsWorkspaceId string = core.outputs.logAnalyticsWorkspaceId

param (
    [Parameter(Mandatory = $true)]
    [string]$Owner
)

# Azure resource configuration
$RESOURCE_GROUP = "rg-credit-risk-dev"
$LOCATION = "centralindia"
$ACR_NAME = "acrcreditrisk$Owner"
$KEY_VAULT_NAME = "kv-creditrisk-$Owner"
$ACA_ENV_NAME = "cae-ai-portfolio-dev"
$ACA_APP_NAME = "credit-risk-api"
$IDENTITY_NAME = "id-credit-risk-api"
$CICD_IDENTITY_NAME = "id-credit-risk-cicd"
$SECRET_NAME = "credit-risk-api-key"

# Retrieve Azure resource details
$ACR_LOGIN_SERVER = az acr show `
    --name $ACR_NAME --query loginServer -o tsv

$ACR_ID = az acr show `
    --name $ACR_NAME --query id -o tsv

$IDENTITY_ID = az identity show `
    --name $IDENTITY_NAME `
    --resource-group $RESOURCE_GROUP `
    --query id -o tsv

$PRINCIPAL_ID = az identity show `
    --name $IDENTITY_NAME `
    --resource-group $RESOURCE_GROUP `
    --query principalId -o tsv

$CICD_CLIENT_ID = az identity show `
    --name $CICD_IDENTITY_NAME `
    --resource-group $RESOURCE_GROUP `
    --query clientId -o tsv

$CICD_PRINCIPAL_ID = az identity show `
    --name $CICD_IDENTITY_NAME `
    --resource-group $RESOURCE_GROUP `
    --query principalId -o tsv

$KEY_VAULT_ID = az keyvault show `
    --name $KEY_VAULT_NAME --query id -o tsv

$KEY_VAULT_URI = az keyvault show `
    --name $KEY_VAULT_NAME `
    --query properties.vaultUri -o tsv

$SECRET_URI = "${KEY_VAULT_URI}secrets/${SECRET_NAME}"

$ACA_ID = az containerapp show `
    --name $ACA_APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --query id -o tsv

$ACA_FQDN = az containerapp show `
    --name $ACA_APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --query properties.configuration.ingress.fqdn -o tsv

$API_URL = "https://$ACA_FQDN"

$AZURE_TENANT_ID = az account show --query tenantId -o tsv

$AZURE_SUBSCRIPTION_ID = az account show --query id -o tsv

Write-Host "Azure configuration initialized." -ForegroundColor Green
Write-Host "Resource Group: $RESOURCE_GROUP"
Write-Host "ACR: $ACR_LOGIN_SERVER"
Write-Host "Key Vault: $KEY_VAULT_NAME"
Write-Host "API URL: $API_URL"
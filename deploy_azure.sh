#!/usr/bin/env bash
set -euo pipefail

#################################
# 1. PARAMETERS & CONTEXT
#################################
# Unique ACR & Resource Group Name
USER_ID=$(whoami | tr '[:upper:]' '[:lower:]' | tr -cd '[:alnum:]' | cut -c 1-10)
RANDOM_ID=$(head /dev/urandom | tr -dc a-z0-9 | head -c 4 ; echo '')

RESOURCE_GROUP="rg-mlops-bank-churn-${RANDOM_ID}"
LOCATION="francecentral"
ACR_NAME="mlops${USER_ID}${RANDOM_ID}"

CONTAINER_APP_NAME="bank-churn"
CONTAINERAPPS_ENV="env-mlops-workshop"
IMAGE_NAME="churn-api"
IMAGE_TAG="v1"
TARGET_PORT=8000

echo "🚀 Starting Azure Deployment for $IMAGE_NAME..."

# Ensure we are in the right directory
if [ ! -f "Dockerfile" ]; then
    echo "❌ Error: Dockerfile not found in current directory."
    echo "Please run this script from the project root: c:\Users\21629\OneDrive\Desktop\Deployment Project\bank-churn-mlops"
    exit 1
fi

#################################
# 2. AZURE SETUP & EXTENSIONS
#################################
echo "Checking Azure CLI status..."
if ! az account show >/dev/null 2>&1; then
    echo "❌ Please run 'az login' first."
    exit 1
fi

echo "Verifying 'containerapp' extension..."
az extension add --name containerapp --upgrade -y --only-show-errors >/dev/null 2>&1

echo "Registering Resource Providers (this might take a minute)..."
az provider register --namespace Microsoft.ContainerRegistry --wait
az provider register --namespace Microsoft.App --wait
az provider register --namespace Microsoft.OperationalInsights --wait

#################################
# 3. RESOURCE CREATION
#################################
echo "Creating Resource Group: $RESOURCE_GROUP ($LOCATION)..."
az group create -n "$RESOURCE_GROUP" -l "$LOCATION" --only-show-errors >/dev/null

echo "Creating Azure Container Registry: $ACR_NAME..."
az acr create \
  --resource-group "$RESOURCE_GROUP" \
  --name "$ACR_NAME" \
  --sku Basic \
  --admin-enabled true \
  --location "$LOCATION" --only-show-errors >/dev/null

ACR_LOGIN_SERVER=$(az acr show --name "$ACR_NAME" --query loginServer -o tsv | tr -d '\r')
ACR_USER=$(az acr credential show -n "$ACR_NAME" --query username -o tsv | tr -d '\r')
ACR_PASS=$(az acr credential show -n "$ACR_NAME" --query "passwords[0].value" -o tsv | tr -d '\r')

#################################
# 4. BUILD & PUSH IMAGE
#################################
echo "Building and Pushing Docker Image..."
FULL_IMAGE_NAME="$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG"

az acr login --name "$ACR_NAME" >/dev/null
docker build -t "$IMAGE_NAME:$IMAGE_TAG" .
docker tag "$IMAGE_NAME:$IMAGE_TAG" "$FULL_IMAGE_NAME"
docker tag "$IMAGE_NAME:$IMAGE_TAG" "$ACR_LOGIN_SERVER/$IMAGE_NAME:latest"
docker push "$FULL_IMAGE_NAME"
docker push "$ACR_LOGIN_SERVER/$IMAGE_NAME:latest"

#################################
# 5. LOGGING & ENVIRONMENT
#################################
LAW_NAME="law-mlops-${USER_ID}"
echo "Setting up Log Analytics: $LAW_NAME..."
az monitor log-analytics workspace create -g "$RESOURCE_GROUP" -n "$LAW_NAME" -l "$LOCATION" --only-show-errors >/dev/null

LAW_ID=$(az monitor log-analytics workspace show -g "$RESOURCE_GROUP" -n "$LAW_NAME" --query customerId -o tsv | tr -d '\r')
LAW_KEY=$(az monitor log-analytics workspace get-shared-keys -g "$RESOURCE_GROUP" -n "$LAW_NAME" --query primarySharedKey -o tsv | tr -d '\r')

echo "Creating Container Apps Environment: $CONTAINERAPPS_ENV..."
az containerapp env create \
  -n "$CONTAINERAPPS_ENV" \
  -g "$RESOURCE_GROUP" \
  -l "$LOCATION" \
  --logs-workspace-id "$LAW_ID" \
  --logs-workspace-key "$LAW_KEY" --only-show-errors >/dev/null

#################################
# 6. DEPLOY CONTAINER APP
#################################
echo "Deploying Container App: $CONTAINER_APP_NAME..."
az containerapp create \
  -n "$CONTAINER_APP_NAME" \
  -g "$RESOURCE_GROUP" \
  --environment "$CONTAINERAPPS_ENV" \
  --image "$FULL_IMAGE_NAME" \
  --ingress external \
  --target-port "$TARGET_PORT" \
  --registry-server "$ACR_LOGIN_SERVER" \
  --registry-username "$ACR_USER" \
  --registry-password "$ACR_PASS" \
  --min-replicas 1 \
  --max-replicas 1 --only-show-errors >/dev/null

#################################
# 7. DONE
#################################
APP_URL=$(az containerapp show -n "$CONTAINER_APP_NAME" -g "$RESOURCE_GROUP" --query properties.configuration.ingress.fqdn -o tsv | tr -d '\r')

echo ""
echo "=========================================="
echo "✅ DEPLOYMENT SUCCESSFUL"
echo "=========================================="
echo "URL: https://$APP_URL"
echo "Health: https://$APP_URL/health"
echo "Docs: https://$APP_URL/docs"
echo "=========================================="
echo "To delete all resources:"
echo "az group delete --name $RESOURCE_GROUP --yes --no-wait"
echo "=========================================="

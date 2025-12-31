#!/bin/bash

# Azure 배포 스크립트
# 사용법: ./deploy-azure.sh

echo "🚀 Azure App Service 배포 시작..."

# 변수 설정
RESOURCE_GROUP="rg-lyrics-app"
LOCATION="koreacentral"
APP_SERVICE_PLAN="plan-lyrics-app"
WEBAPP_NAME="lyrics-app-$RANDOM"  # 고유한 이름 생성

echo "📦 리소스 정보:"
echo "  - Resource Group: $RESOURCE_GROUP"
echo "  - Location: $LOCATION"
echo "  - App Service Plan: $APP_SERVICE_PLAN"
echo "  - Web App Name: $WEBAPP_NAME"
echo ""

# Azure 로그인 확인
echo "🔐 Azure 로그인 확인..."
az account show > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "Azure에 로그인해주세요..."
    az login
fi

# 리소스 그룹 생성
echo "📁 리소스 그룹 생성..."
az group create --name $RESOURCE_GROUP --location $LOCATION

# App Service Plan 생성 (B1: Basic)
echo "📋 App Service Plan 생성..."
az appservice plan create \
    --name $APP_SERVICE_PLAN \
    --resource-group $RESOURCE_GROUP \
    --sku B1 \
    --is-linux

# Web App 생성
echo "🌐 Web App 생성..."
az webapp create \
    --name $WEBAPP_NAME \
    --resource-group $RESOURCE_GROUP \
    --plan $APP_SERVICE_PLAN \
    --runtime "PYTHON:3.10"

# Startup Command 설정
echo "⚙️  Startup Command 설정..."
az webapp config set \
    --name $WEBAPP_NAME \
    --resource-group $RESOURCE_GROUP \
    --startup-file "gunicorn --bind=0.0.0.0:8000 --timeout 600 lyrics_app:app"

# 환경 변수 설정
echo "🔑 환경 변수 설정..."
read -p "Genius API Token을 입력하세요: " GENIUS_TOKEN
az webapp config appsettings set \
    --name $WEBAPP_NAME \
    --resource-group $RESOURCE_GROUP \
    --settings GENIUS_API_TOKEN="$GENIUS_TOKEN"

# 로컬 Git 배포 설정
echo "📤 배포 설정..."
az webapp deployment source config-local-git \
    --name $WEBAPP_NAME \
    --resource-group $RESOURCE_GROUP

# 배포 자격 증명 가져오기
echo "🔐 배포 자격 증명 가져오기..."
PUBLISH_URL=$(az webapp deployment list-publishing-credentials \
    --name $WEBAPP_NAME \
    --resource-group $RESOURCE_GROUP \
    --query scmUri -o tsv)

# Git remote 추가
echo "🔗 Git remote 추가..."
git remote remove azure 2>/dev/null
git remote add azure $PUBLISH_URL

echo ""
echo "✅ Azure 설정 완료!"
echo ""
echo "📝 다음 명령어로 배포하세요:"
echo "   git add ."
echo "   git commit -m 'Initial deployment'"
echo "   git push azure main"
echo ""
echo "🌐 앱 URL: https://$WEBAPP_NAME.azurewebsites.net"
echo ""

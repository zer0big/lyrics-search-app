# Azure 배포 PowerShell 스크립트
# 사용법: .\deploy-azure.ps1

Write-Host "🚀 Azure App Service 배포 시작..." -ForegroundColor Cyan

# 변수 설정
$RESOURCE_GROUP = "rg-lyrics-app"
$LOCATION = "koreacentral"
$APP_SERVICE_PLAN = "plan-lyrics-app"
$WEBAPP_NAME = "lyrics-app-$(Get-Random -Maximum 99999)"

Write-Host "`n📦 리소스 정보:" -ForegroundColor Yellow
Write-Host "  - Resource Group: $RESOURCE_GROUP"
Write-Host "  - Location: $LOCATION"
Write-Host "  - App Service Plan: $APP_SERVICE_PLAN"
Write-Host "  - Web App Name: $WEBAPP_NAME"

# Azure 로그인 확인
Write-Host "`n🔐 Azure 로그인 확인..." -ForegroundColor Cyan
$account = az account show 2>$null
if (!$account) {
    Write-Host "Azure에 로그인해주세요..." -ForegroundColor Yellow
    az login
}

# 리소스 그룹 생성
Write-Host "`n📁 리소스 그룹 생성..." -ForegroundColor Cyan
az group create --name $RESOURCE_GROUP --location $LOCATION

# App Service Plan 생성
Write-Host "`n📋 App Service Plan 생성..." -ForegroundColor Cyan
az appservice plan create `
    --name $APP_SERVICE_PLAN `
    --resource-group $RESOURCE_GROUP `
    --sku B1 `
    --is-linux

# Web App 생성
Write-Host "`n🌐 Web App 생성..." -ForegroundColor Cyan
az webapp create `
    --name $WEBAPP_NAME `
    --resource-group $RESOURCE_GROUP `
    --plan $APP_SERVICE_PLAN `
    --runtime "PYTHON:3.10"

# Startup Command 설정
Write-Host "`n⚙️  Startup Command 설정..." -ForegroundColor Cyan
az webapp config set `
    --name $WEBAPP_NAME `
    --resource-group $RESOURCE_GROUP `
    --startup-file "gunicorn --bind=0.0.0.0:8000 --timeout 600 lyrics_app:app"

# 환경 변수 설정
Write-Host "`n🔑 환경 변수 설정..." -ForegroundColor Cyan
$GENIUS_TOKEN = Read-Host "Genius API Token을 입력하세요"
az webapp config appsettings set `
    --name $WEBAPP_NAME `
    --resource-group $RESOURCE_GROUP `
    --settings GENIUS_API_TOKEN="$GENIUS_TOKEN"

# 로컬 Git 배포 설정
Write-Host "`n📤 배포 설정..." -ForegroundColor Cyan
az webapp deployment source config-local-git `
    --name $WEBAPP_NAME `
    --resource-group $RESOURCE_GROUP

# 배포 자격 증명 가져오기
Write-Host "`n🔐 배포 URL 가져오기..." -ForegroundColor Cyan
$PUBLISH_URL = az webapp deployment list-publishing-credentials `
    --name $WEBAPP_NAME `
    --resource-group $RESOURCE_GROUP `
    --query scmUri -o tsv

# Git remote 추가
Write-Host "`n🔗 Git remote 추가..." -ForegroundColor Cyan
git remote remove azure 2>$null
git remote add azure $PUBLISH_URL

Write-Host "`n✅ Azure 설정 완료!" -ForegroundColor Green
Write-Host "`n📝 다음 명령어로 배포하세요:" -ForegroundColor Yellow
Write-Host "   git add ."
Write-Host "   git commit -m 'Initial deployment'"
Write-Host "   git push azure main"
Write-Host "`n🌐 앱 URL: https://$WEBAPP_NAME.azurewebsites.net" -ForegroundColor Green
Write-Host ""

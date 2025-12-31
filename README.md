# 🎵 Lyrics Search & Translation App

가수 및 노래 검색을 통해 가사를 찾고 한국어로 해석해주는 웹 서비스입니다.

## ✨ 주요 기능

1. **가사 검색**: Genius API를 활용한 노래 가사 검색
2. **한국어 번역**: 원문 가사와 한국어 해석 나란히 제공
3. **곡 분석**: AI 기반 곡 스타일 및 테마 분석
4. **공식 링크**: Genius 페이지 및 가사 전문 바로가기

## 🌐 Live Demo

- **URL**: https://lyrics-app-98970.azurewebsites.net
- **위치**: Azure Korea Central

## 🛠️ 기술 스택

| 구분 | 기술 |
|------|------|
| Backend | Python 3.10, Flask 3.0.0 |
| API | Genius API |
| 호스팅 | Azure App Service (Linux) |
| 모니터링 | Azure Application Insights |

## 📁 프로젝트 구조

```
lyrics-search-app/
├── lyrics_app.py          # Flask 메인 애플리케이션
├── requirements.txt       # Python 패키지 의존성
├── .env.example          # 환경변수 템플릿
├── .gitignore            # Git 제외 파일
├── startup.sh            # Azure 시작 스크립트
├── deploy-azure.ps1      # PowerShell 배포 스크립트
├── deploy-azure.sh       # Bash 배포 스크립트
└── README.md             # 프로젝트 문서
```

## 🚀 로컬 실행

### 1. 환경 설정

```bash
# 가상환경 생성 및 활성화
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# 패키지 설치
pip install -r requirements.txt
```

### 2. 환경 변수 설정

```bash
# .env 파일 생성
cp .env.example .env

# GENIUS_API_TOKEN 설정
# https://genius.com/api-clients 에서 토큰 발급
```

### 3. 실행

```bash
python lyrics_app.py
# 브라우저에서 http://localhost:5000 접속
```

## ☁️ Azure 배포

### 필수 조건

- Azure CLI 설치
- Azure 구독

### 배포 방법

```powershell
# PowerShell
.\deploy-azure.ps1 -ResourceGroup rg-lyrics-app -Location koreacentral

# 또는 Azure CLI 직접 사용
az webapp up --name lyrics-app-98970 --resource-group rg-lyrics-app --runtime "PYTHON:3.10"
```

### 환경 변수 설정 (Azure)

```bash
az webapp config appsettings set \
  --name lyrics-app-98970 \
  --resource-group rg-lyrics-app \
  --settings GENIUS_API_TOKEN=your_token_here
```

## 🔐 보안 설정

| 설정 | 상태 | 설명 |
|------|------|------|
| HTTPS Only | ✅ 활성화 | 모든 HTTP 요청 HTTPS 리다이렉트 |
| TLS Version | 1.2+ | 최소 TLS 버전 |
| FTPS Only | ✅ 활성화 | 안전한 FTP 연결만 허용 |

## 📊 모니터링

- **Application Insights**: `lyrics-app-98970-insights`
- **Instrumentation Key**: `c7d81ca6-0708-4ee7-b40c-9af26704665e`

### 주요 메트릭

- 요청 수 및 응답 시간
- 오류율 및 예외
- 사용자 세션

## 🔧 API 엔드포인트

| 엔드포인트 | 메소드 | 설명 |
|-----------|--------|------|
| `/` | GET | 메인 검색 페이지 |
| `/search` | POST | 노래 검색 |
| `/api/translate` | POST | 가사 번역 (샘플) |
| `/api/analyze` | POST | 곡 분석 |
| `/health` | GET | 상태 체크 |

## 📝 환경 변수

| 변수명 | 필수 | 설명 |
|--------|------|------|
| `GENIUS_API_TOKEN` | ✅ | Genius API 액세스 토큰 |
| `PORT` | ❌ | 서버 포트 (기본: 5000) |

## 📜 라이선스

MIT License

## 👨‍💻 개발자

- **GitHub**: zerobig
- **Email**: azure-mvp@zerobig.kr

---

**Made with ❤️ using Python, Flask, and Azure**

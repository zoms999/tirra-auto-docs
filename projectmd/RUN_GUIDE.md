# Tirra Auto Docs 실행 가이드

## 📋 목차
- [사전 준비](#사전-준비)
- [백엔드 실행](#백엔드-실행)
- [프론트엔드 실행](#프론트엔드-실행)
- [API 테스트](#api-테스트)
- [트러블슈팅](#트러블슈팅)

---

## 🔧 사전 준비

### 1. 필수 소프트웨어 설치
- **Python 3.10+** (백엔드)
- **Node.js 20+** (프론트엔드)
- **PostgreSQL 14+** with pgvector extension (선택사항)

### 2. 환경 변수 설정

프로젝트 루트에 `.env` 파일 생성:

```env
# API Keys
GEMINI_API_KEY=your_gemini_api_key_here

# Database Settings (선택사항 - RAG 기능 사용 시)
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASS=your_password
DB_NAME=vectordb
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/vectordb
```

### 3. Python 패키지 설치

```bash
pip install fastapi uvicorn python-dotenv pydantic psycopg2-binary google-generativeai
```

또는 requirements.txt가 있다면:
```bash
pip install -r requirements.txt
```

### 4. 프론트엔드 패키지 설치

```bash
cd frontend
npm install
```

---

## 🚀 백엔드 실행

### 방법 1: uvicorn 직접 실행 (권장)

```bash
# 프로젝트 루트에서
python -m uvicorn src.api.rag_api:app --reload --port 8000
```

### 방법 2: 스크립트 실행

```bash
python main.py
```

### 실행 확인

백엔드가 정상 실행되면 다음 메시지가 표시됩니다:

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [xxxxx] using StatReload
[RAG API] 초기화 완료 ✅
INFO:     Application startup complete.
```

### API 문서 접근

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **헬스 체크**: http://localhost:8000/api/health

---

## 🎨 프론트엔드 실행

### 1. 환경 변수 설정

`frontend/.env.local` 파일 생성:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

### 2. 개발 서버 실행

```bash
cd frontend
npm run dev
```

### 3. 접속

브라우저에서 http://localhost:3000 접속

---

## 🧪 API 테스트

### 1. 헬스 체크

```bash
curl http://localhost:8000/api/health
```

### 2. 통계 조회

```bash
curl http://localhost:8000/api/stats
```

### 3. RAG 질의 (POST)

```bash
curl -X POST "http://localhost:8000/api/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "로그인 처리하는 폼이 어디 있어?",
    "top_k": 5
  }'
```

### 4. 시맨틱 검색 (GET)

```bash
curl "http://localhost:8000/api/search?q=로그인&top_k=5&threshold=0.25"
```

### 5. 저장소 목록 조회

```bash
curl http://localhost:8000/api/repos
```

---

## 🔍 트러블슈팅

### 백엔드 문제

#### 1. "No module named 'google'" 오류
```bash
pip install google-generativeai
```

#### 2. "No module named 'fastapi'" 오류
```bash
pip install fastapi uvicorn
```

#### 3. DB 연결 오류
- PostgreSQL이 실행 중인지 확인
- `.env` 파일의 DB 설정 확인
- pgvector extension 설치 확인:
  ```sql
  CREATE EXTENSION IF NOT EXISTS vector;
  ```

#### 4. 포트 충돌 (8000번 포트 사용 중)
```bash
# 다른 포트로 실행
python -m uvicorn src.api.rag_api:app --reload --port 8080
```

### 프론트엔드 문제

#### 1. "Cannot find module" 오류
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

#### 2. Turbopack 오류 (Windows 환경)
Next.js 16.1.6의 Turbopack에 알려진 이슈가 있습니다. 다음 방법 시도:

```bash
# 방법 1: Turbopack 비활성화 환경변수
set NEXT_DISABLE_TURBOPACK=1
npm run dev
```

```bash
# 방법 2: Next.js 다운그레이드
npm install next@15.0.0
```

#### 3. 포트 충돌 (3000번 포트 사용 중)
```bash
# 다른 포트로 실행
npx next dev -p 3001
```

#### 4. API 연결 오류
- 백엔드가 실행 중인지 확인
- `frontend/.env.local` 파일의 API URL 확인
- CORS 설정 확인 (백엔드에서 이미 설정됨)

---

## 📊 주요 엔드포인트

### RAG & Search
- `POST /api/ask` - RAG 기반 자연어 질의응답
- `GET /api/search` - 시맨틱 코드 검색

### Repository Management
- `GET /api/repos` - 저장소 목록
- `POST /api/repos` - 저장소 추가
- `DELETE /api/repos/{id}` - 저장소 삭제
- `GET /api/repos/{repo_id}/files` - 저장소 파일 목록

### Analysis
- `POST /api/analysis/full` - 전체 분석 시작
- `DELETE /api/analysis/{job_id}` - 분석 중지
- `GET /api/analysis/logs/{job_id}` - 실시간 분석 로그 (SSE)

### Documentation & Flow
- `GET /api/docs` - 문서 목록
- `GET /api/flow/{repo_id}` - 플로우 차트 데이터

### System
- `GET /api/health` - 헬스 체크
- `GET /api/stats` - DB 통계

---

## 🎯 빠른 시작 (Quick Start)

### Windows (PowerShell)

```powershell
# 1. 백엔드 실행 (터미널 1)
python -m uvicorn src.api.rag_api:app --reload --port 8000

# 2. 프론트엔드 실행 (터미널 2)
cd frontend
npm run dev
```

### Linux/Mac (Bash)

```bash
# 1. 백엔드 실행 (터미널 1)
python -m uvicorn src.api.rag_api:app --reload --port 8000

# 2. 프론트엔드 실행 (터미널 2)
cd frontend && npm run dev
```

---

## 📝 참고사항

1. **DB 없이 실행**: PostgreSQL 없이도 백엔드는 실행되며, Mock API는 정상 작동합니다.
2. **RAG 기능**: 실제 RAG 기능을 사용하려면 PostgreSQL + pgvector + 임베딩 데이터가 필요합니다.
3. **개발 모드**: `--reload` 옵션으로 코드 변경 시 자동 재시작됩니다.
4. **프로덕션 배포**: 프로덕션 환경에서는 `--reload` 제거 및 worker 수 조정이 필요합니다.

---

## 🆘 추가 도움말

문제가 계속되면 다음을 확인하세요:

1. Python 버전: `python --version`
2. Node.js 버전: `node --version`
3. 설치된 패키지: `pip list` / `npm list`
4. 포트 사용 확인: `netstat -ano | findstr :8000` (Windows)
5. 로그 확인: 터미널 출력 메시지 검토

---

**현재 실행 상태**:
- ✅ 백엔드: http://localhost:8000 (실행 중)
- ⚠️ 프론트엔드: Turbopack 이슈로 인해 수동 설정 필요

**마지막 업데이트**: 2026-03-10

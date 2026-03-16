# Tirra Auto-Docs v2 - Vercel 배포 가이드

## 🚀 빠른 배포

### 1. Vercel CLI 설치

```bash
npm install -g vercel
```

### 2. Vercel 로그인

```bash
vercel login
```

### 3. 프로젝트 배포

```bash
# 프로젝트 루트에서 실행
vercel

# 프로덕션 배포
vercel --prod
```

## 📁 배포 구조

```
tirra-auto-docs/
├── html/
│   └── index.html          # 메인 아키텍처 문서 (배포됨)
├── vercel.json             # Vercel 설정
└── .vercelignore           # 배포 제외 파일
```

## ⚙️ Vercel 설정 (vercel.json)

```json
{
  "version": 2,
  "builds": [
    {
      "src": "html/index.html",
      "use": "@vercel/static"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "/html/$1"
    }
  ]
}
```

## 🌐 배포 후 접속

배포가 완료되면 Vercel이 자동으로 URL을 생성합니다:

- **프리뷰**: `https://tirra-auto-docs-[random].vercel.app`
- **프로덕션**: `https://tirra-auto-docs.vercel.app` (커스텀 도메인 설정 가능)

## 🔧 커스텀 도메인 설정

1. Vercel 대시보드 접속
2. 프로젝트 선택
3. Settings → Domains
4. 도메인 추가 및 DNS 설정

## 📝 배포 제외 항목

`.vercelignore`에 다음 항목들이 제외됩니다:

- Python 소스 코드 (`src/`, `main.py`)
- 가상 환경 (`venv/`)
- 환경 변수 (`.env`)
- Git 레포지토리 (`.repos/`)
- 생성된 문서 (`docs/`)
- 데이터베이스 파일

## 🎨 배포된 페이지

- **메인 페이지**: WinForms 문서화 AI v2 아키텍처
- **반응형 디자인**: 모바일/태블릿/데스크톱 지원
- **다크 테마**: 개발자 친화적 UI
- **애니메이션**: 부드러운 페이드인 효과

## 🔄 업데이트 배포

코드 변경 후 재배포:

```bash
# Git push 후 자동 배포 (GitHub 연동 시)
git add .
git commit -m "Update architecture docs"
git push

# 또는 수동 배포
vercel --prod
```

## 🔗 GitHub 연동 (권장)

1. Vercel 대시보드에서 "Import Project"
2. GitHub 레포지토리 선택
3. 자동 배포 설정 완료

이후 `main` 브랜치에 push하면 자동으로 배포됩니다.

## 📊 배포 상태 확인

```bash
# 배포 목록 확인
vercel ls

# 특정 배포 상세 정보
vercel inspect [deployment-url]

# 로그 확인
vercel logs [deployment-url]
```

## 🛠️ 문제 해결

### 배포 실패 시

1. `vercel.json` 설정 확인
2. `.vercelignore` 파일 확인
3. `html/index.html` 파일 존재 확인

### 404 에러 발생 시

- `vercel.json`의 routes 설정 확인
- 파일 경로가 올바른지 확인

### 스타일이 깨질 때

- HTML 파일의 인라인 CSS 확인
- 외부 리소스 URL 확인 (Google Fonts 등)

## 💡 팁

- **프리뷰 배포**: `vercel` (테스트용)
- **프로덕션 배포**: `vercel --prod` (실제 서비스용)
- **환경 변수**: Vercel 대시보드에서 설정 가능
- **분석**: Vercel Analytics 활성화 가능

## 📞 지원

- Vercel 문서: https://vercel.com/docs
- Vercel 커뮤니티: https://github.com/vercel/vercel/discussions

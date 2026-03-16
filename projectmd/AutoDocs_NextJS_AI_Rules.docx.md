

**AutoDocs**  
Next.js 프론트엔드  AI 개발 지시 문서

*Antigravity AI 전용  ·  Cursor Rules & Development Plan*

| 버전 | v1.0  ·  2026 |
| :---: | :---: |
| **대상 AI** | Antigravity  (Cursor IDE) |
| **프레임워크** | Next.js 15  ·  TypeScript  ·  Tailwind 4 |
| **백엔드 연동** | FastAPI  ·  PostgreSQL  ·  pgvector |

*이 문서는 Antigravity AI가 AutoDocs Next.js 프론트엔드를 일관되고 고품질로 개발하기 위한*  
*코딩 규칙, 폴더 구조, API 연동 계약, 페이지 스펙, 단계별 개발 플랜을 정의합니다.*

# **1\. 프로젝트 컨텍스트**

## **1.1 AutoDocs 시스템 개요**

AutoDocs는 **사내 WinForms C\# 코드베이스를 자동 분석·문서화하는 AI 파이프라인**입니다. 이 Next.js 프론트엔드는 그 시스템의 **관리 UI \+ RAG 챗봇 인터페이스** 역할을 담당합니다.

| 구성 요소 | 역할 및 기술 |
| :---- | :---- |
| Next.js 15 Frontend | 저장소 관리 · 분석 실행 제어 · 문서 탐색 · 화면 흐름도 · AI 챗봇 UI |
| FastAPI Backend | Git 수집 · AST 파싱 · Gemini API 호출 · 임베딩 생성 · 문서 생성 |
| PostgreSQL \+ pgvector | 코드 청크 메타데이터 · 768차원 임베딩 벡터 · AI 분석 캐시 |
| Gemini API | gemini-2.5-flash (문서 생성) · gemini-embedding-001 (벡터) |

## **1.2 프론트엔드가 다루는 5개 핵심 도메인**

| 저장소Git URL 등록 · 동기화 | 분석전체 · 증분 · XML 주석 | 문서Form/Class 문서 탐색 | 흐름도ShowDialog 시각화 | 챗봇RAG 자연어 질의 |
| :---: | :---: | :---: | :---: | :---: |

# **2\. 기술 스택 & 의존성**

## **2.1 핵심 패키지**

| 패키지 | 버전 · 용도 |
| :---- | :---- |
| next | 15.x — App Router, Server Components, Server Actions, Turbopack |
| react / react-dom | 19.x — concurrent rendering |
| typescript | 5.x — strict 모드 강제 |
| tailwindcss | 4.x — utility-first 스타일링 (PostCSS) |
| shadcn/ui | 최신 — Radix 기반 접근성 컴포넌트 (Button, Dialog, Sheet 등) |
| zustand | 5.x — 전역 클라이언트 상태 (repos, analysis, chat) |
| @tanstack/react-query | 5.x — 서버 상태 페칭 · 캐싱 · 낙관적 업데이트 |
| axios | 1.x — HTTP 클라이언트 (인터셉터 기반 토큰 처리) |
| zod | 3.x — API 응답 런타임 유효성 검사 |
| reactflow | 11.x — 화면 흐름도 다이어그램 (드래그·줌) |
| mermaid | 11.x — Mermaid 코드 렌더링 |
| react-markdown | 9.x — AI 응답 Markdown 렌더링 |
| highlight.js | 11.x — 코드 스니펫 신택스 하이라이팅 |
| lucide-react | 최신 — 아이콘 라이브러리 |
| date-fns | 3.x — 날짜 포맷 유틸리티 |
| framer-motion | 11.x — 페이지 전환 · UI 애니메이션 |

## **2.2 개발 도구**

| 도구 | 설정 및 용도 |
| :---- | :---- |
| ESLint | next/core-web-vitals \+ @typescript-eslint/recommended |
| Prettier | tabWidth:2 · singleQuote:true · semi:false · printWidth:100 |
| Husky \+ lint-staged | pre-commit: lint \+ format 자동 실행 |
| Jest \+ RTL | 컴포넌트 단위 테스트 (jsdom 환경) |
| Playwright | E2E 시나리오 테스트 (저장소 등록 → 분석 → 문서 조회) |
| Storybook | 컴포넌트 독립 개발 · 비주얼 문서화 |
| Bundle Analyzer | @next/bundle-analyzer — 번들 사이즈 측정 |

# **3\. 프로젝트 폴더 구조**

|  | 원칙  App Router \+ feature-slice 아키텍처. 도메인 기능별로 독립 폴더에 컴포넌트·훅·타입을 함께 위치시킵니다. |
| :---- | :---- |

| 경로 | 설명 |
| :---- | :---- |
| src/app/ | Next.js App Router 루트 |
| src/app/(dashboard)/layout.tsx | 공통 레이아웃 — Sidebar \+ Header |
| src/app/(dashboard)/page.tsx | 대시보드 홈 |
| src/app/repos/page.tsx | 저장소 관리 페이지 |
| src/app/repos/\[id\]/page.tsx | 저장소 상세 |
| src/app/analysis/page.tsx | 분석 실행 페이지 |
| src/app/docs/page.tsx | 문서 브라우저 페이지 |
| src/app/docs/\[id\]/page.tsx | 문서 상세 페이지 |
| src/app/flow/page.tsx | 화면 흐름도 페이지 |
| src/app/chat/page.tsx | AI 챗봇 페이지 |
| src/app/api/ | Next.js Route Handlers (proxy · webhook) |
| src/components/ui/ | shadcn/ui 재사용 컴포넌트 |
| src/components/layout/ | Sidebar · Header · Breadcrumb · ThemeToggle |
| src/features/repos/ | 저장소 기능 — 컴포넌트 · hooks · types |
| src/features/analysis/ | 분석 실행 — LogViewer · ProgressBar · hooks |
| src/features/docs/ | 문서 탐색 — DocTable · DocDetail · hooks |
| src/features/flow/ | 흐름도 — FlowDiagram · MermaidPanel · hooks |
| src/features/chat/ | 챗봇 — MessageList · ChatInput · hooks |
| src/lib/api/ | FastAPI axios 클라이언트 \+ 엔드포인트 함수 모음 |
| src/lib/schemas/ | Zod 스키마 — Repo · Analysis · Doc · Chat 타입 |
| src/store/ | Zustand 스토어 — repoStore · analysisStore · chatStore |
| src/hooks/ | 공통 커스텀 훅 — useSSE · useDebounce · useLocalStorage |
| src/types/ | 전역 TypeScript 타입 정의 |
| src/constants/ | API URL · 상수값 · 컬러 토큰 |
| .env.local | NEXT\_PUBLIC\_API\_URL · NEXT\_PUBLIC\_WS\_URL |

# **4\. 코딩 규칙  (Antigravity AI 필수 준수)**

|  | ⚠ 경고  아래 규칙을 위반한 코드는 PR 리뷰에서 즉시 반려됩니다. 모든 생성 코드에 자동 적용하십시오. |
| :---- | :---- |

## **4.1 TypeScript 규칙**

* strict: true 강제 — tsconfig.json에서 완화 금지

* any 타입 사용 절대 금지 — unknown \+ 타입 가드 패턴 사용

* 모든 API 응답은 Zod 스키마로 parse() 후 사용

* 함수 반환 타입 명시 (void · Promise\<T\> 포함)

* enum 키워드 금지 — as const 객체 \+ 타입 추출 패턴 사용

* interface: 객체 형태 정의 / type: Union · Intersection에만 사용

올바른 enum 대체 패턴:

// ❌ 금지

enum AnalysisMode { FULL \= 'full', INCREMENTAL \= 'incremental' }

// ✅ 올바른 방식

const ANALYSIS\_MODE \= { FULL: 'full', INCREMENTAL: 'incremental' } as const

type AnalysisMode \= typeof ANALYSIS\_MODE\[keyof typeof ANALYSIS\_MODE\]

## **4.2 컴포넌트 작성 규칙**

* 모든 컴포넌트는 함수형 컴포넌트 — class component 금지

* 파일명: 컴포넌트는 PascalCase.tsx · 훅·유틸은 camelCase.ts

* Props 타입은 인터페이스로 파일 상단에 명시적 정의

* 컴포넌트당 1 파일 — 200줄 초과 시 분리 검토

* default export 사용 (라이브러리 컴포넌트는 named export)

* 모든 컴포넌트에 로딩 상태 Skeleton UI 구현 필수

* 데이터 없는 경우 EmptyState 컴포넌트 구현 필수

## **4.3 서버 컴포넌트 vs 클라이언트 컴포넌트**

| 구분 | 적용 기준 |
| :---- | :---- |
| Server Component (기본) | 데이터 페칭 · SEO 필요 · 상호작용 없는 UI에 사용 |
| 'use client' 선언 | useState · useEffect · 이벤트 핸들러 · 브라우저 API 사용 시 |
| 'use server' 선언 | Server Action — Form 제출 · 서버 직접 DB 조작 |
| RSC → Client 전달 | 서버에서 fetch → Client Component에 props로 전달 (기본 패턴) |

## **4.4 데이터 페칭 규칙**

* 서버 컴포넌트: Next.js 확장 fetch() 직접 사용 (캐싱 태그 활용)

* 클라이언트 컴포넌트: TanStack Query useQuery / useMutation 사용

* 직접 fetch \+ useEffect 패턴 금지 (TanStack Query로 대체)

* loading.tsx · error.tsx 필수 구현 (모든 라우트 세그먼트)

* 낙관적 업데이트: 분석 시작 · 저장소 삭제 등 UX 중요 액션에 적용

* SSE 스트리밍: 분석 로그 실시간 표시에 useSSE 훅 사용

## **4.5 스타일링 규칙**

* Tailwind CSS utility-first 원칙 준수

* 인라인 style={{ }} 금지 — Tailwind 클래스 또는 CSS Module 사용

* 색상 토큰은 tailwind.config.ts 에 중앙 정의 후 참조

* 다크 모드: dark: prefix Tailwind 클래스로 구현

* 반응형: sm: md: lg: xl: 브레이크포인트 모두 구현 (min-width: 375px 기준)

* shadcn/ui 커스터마이징 시 className prop \+ cn() 헬퍼 사용

* 복잡한 전환 애니메이션은 Framer Motion 사용

## **4.6 상태 관리 원칙**

| 상태 유형 | 관리 방법 |
| :---- | :---- |
| 서버 상태 (목록·결과 등) | TanStack Query — useQuery / useMutation |
| 전역 UI 상태 (선택·이력 등) | Zustand 스토어 (src/store/) |
| URL 상태 (필터·검색·페이지) | useSearchParams \+ useRouter |
| 로컬 UI 상태 (모달 열림 등) | useState |
| 폼 상태 | React Hook Form \+ Zod resolver |

## **4.7 API 연동 규칙**

* src/lib/api/ 에 엔드포인트별 함수 집중 관리

* 환경변수 NEXT\_PUBLIC\_API\_URL 으로 베이스 URL 관리

* 모든 응답: Zod parse() → 타입 안전 보장

* 에러 응답: 공통 ApiError 클래스로 통일 처리

* SSE: 분석 실시간 로그 스트리밍 (EventSource)

* WebSocket: AI 챗봇 스트리밍 응답

* 하드코딩된 URL 문자열 금지 — src/constants/api.ts 상수 사용

## **4.8 에러 처리 규칙**

* 모든 비동기 함수: try/catch 또는 TanStack Query onError 처리 필수

* 사용자 노출 에러 메시지는 한국어로 작성

* 개발 환경: console.error \+ 상세 stack / 프로덕션: 추상화된 메시지

* 404 / 500 커스텀 에러 페이지 구현 필수 (not-found.tsx · error.tsx)

# **5\. FastAPI 백엔드 연동 계약**

## **5.1 공통 규칙**

* Base URL: process.env.NEXT\_PUBLIC\_API\_URL  (기본: http://localhost:8000)

* 인증: Authorization: Bearer {token} 헤더

* 응답 포맷: application/json

* 에러 형식: { detail: string, code: string, status: number }

* 타임아웃: 일반 API 10초 · 분석 시작 30초 · SSE 무제한

## **5.2 엔드포인트 목록**

| Method \+ Path | 기능 | 요청/응답 주요 필드 |
| :---- | :---- | :---- |
| GET  /api/repos | 저장소 목록 조회 | → Repo\[\] |
| POST /api/repos | 저장소 등록 | { name, url, branch, auth\_type, token? } → Repo |
| DELETE /api/repos/{id} | 저장소 삭제 | → { ok: true } |
| POST /api/repos/{id}/test | Git 연결 테스트 | → { connected: bool, message: string } |
| POST /api/analysis/full | 전체 분석 실행 | { repo\_id, options } → { job\_id } |
| POST /api/analysis/incremental | 증분 분석 실행 | { repo\_id } → { job\_id } |
| POST /api/analysis/xml | XML 주석 삽입 | { repo\_id, dry\_run } → { job\_id } |
| GET  /api/analysis/status/{job\_id} | 작업 상태 조회 | → { status, progress, started\_at } |
| GET  /api/analysis/logs/{job\_id} SSE | 실시간 로그 스트리밍 | → EventStream\<AnalysisLog\> |
| DELETE /api/analysis/{job\_id} | 분석 중단 | → { ok: true } |
| GET  /api/docs | 문서 목록 조회 | ?repo\&type\&search\&page → DocMeta\[\] |
| GET  /api/docs/{id} | 문서 상세 조회 | → DocDetail |
| GET  /api/flow/{repo\_id} | 흐름 그래프 데이터 | → { nodes, edges } |
| POST /api/chat/ask | 챗봇 질의 | { question, repo\_id? } → ChatResponse |
| WS   /api/chat/stream | 챗봇 스트리밍 | WebSocket — 토큰 단위 스트리밍 |
| GET  /api/dashboard/stats | 대시보드 통계 | → { repos, files, forms, pipeline } |

## **5.3 SSE 스트리밍 훅 패턴**

// src/hooks/useSSE.ts

export function useSSE(url: string, onMessage: (data: unknown) \=\> void) {

  useEffect(() \=\> {

    const es \= new EventSource(url)

    es.onmessage \= (e) \=\> onMessage(JSON.parse(e.data))

    es.onerror   \= () \=\> es.close()

    return () \=\> es.close()

  }, \[url\])

}

# **6\. 페이지별 UI 컴포넌트 스펙**

| 6.1  대시보드  /dashboard |
| :---- |

| 컴포넌트 | 구현 내용 |
| :---- | :---- |
| StatCards | 저장소 수 · 분석 파일 수 · Form 수 — 숫자 카운트업 애니메이션 (framer-motion) |
| PipelineStatus | Git수집→파싱→AI분석→임베딩→문서생성 5단계 진행률 바 |
| RepoSummaryList | 저장소별 상태 표시 (동기화됨·대기·오류) \+ 마지막 동기화 시각 |
| RecentDocsList | 최근 생성 문서 5개, 클릭 시 /docs/{id} 이동 |
| ActivityFeed | 최근 분석 이벤트 타임라인 — SSE 실시간 업데이트 |

| 6.2  저장소 관리  /repos |
| :---- |

| 컴포넌트 | 구현 내용 |
| :---- | :---- |
| RepoAddForm | Git URL · Branch · 인증(HTTP/SSH/Token) · Token 입력 \+ 연결 테스트 버튼 |
| RepoCard | 상태 도트 · 파일수 · Form수 · 마지막 동기화 표시 |
| AnalysisActionButtons | 전체분석 · 증분분석 · XML주석 버튼 (진행 중 비활성) |
| AnalysisProgressBar | SSE 연동 실시간 진행률 (% \+ 단계명) |
| DeleteConfirmModal | shadcn AlertDialog 삭제 확인 |

| 6.3  분석 실행  /analysis |
| :---- |

| 컴포넌트 | 구현 내용 |
| :---- | :---- |
| RepoSelector | 분석 대상 저장소 선택 (라디오 카드 형태) |
| ModeSelector | 전체 · 증분 · XML 모드 라디오 카드 \+ 설명 |
| OptionsPanel | 토글 스위치: Designer.cs 제외 · 임베딩 생성 · XML 삽입 · Dry-run · 배치 크기 |
| LogViewer | SSE 실시간 로그, 레벨별 색상 (INFO·WARN·ERROR·DONE), 자동 스크롤, 클리어 버튼 |
| AnalysisHistoryTable | 과거 실행 이력 — 상태 · 모드 · 처리 파일수 · 소요시간 |
| AbortButton | 진행 중 분석 중단 (DELETE /api/analysis/{job\_id}) |

| 6.4  문서 브라우저  /docs |
| :---- |

| 컴포넌트 | 구현 내용 |
| :---- | :---- |
| DocSearchBar | 클래스명 \+ 설명 텍스트 검색 — debounce 300ms · URL searchParams 동기화 |
| DocFilterBar | 저장소 드롭다운 \+ 유형(Form·Class) 필터 버튼 |
| DocTable | 클래스명 · 저장소 · 유형 · 요약 · 라인수 · 이벤트수 · 분석일 |
| DocDetailSheet | shadcn Sheet — 개요 · XML 미리보기 · 이벤트 핸들러 테이블 · 연결 화면 |
| XmlPreview | highlight.js Syntax highlight 코드 블록 \+ 복사 버튼 |
| EventHandlerTable | 핸들러명 · 트리거 · 동작 설명 테이블 |
| DownloadButton | Markdown 문서 파일 다운로드 |

| 6.5  화면 흐름도  /flow |
| :---- |

| 컴포넌트 | 구현 내용 |
| :---- | :---- |
| RepoFlowSelector | 저장소 선택 드롭다운 |
| FlowDiagram | ReactFlow — Form 노드 \+ ShowDialog 엣지 · 드래그 · 줌 · 노드 클릭 시 문서 상세 연동 |
| NodeTooltip | Form 노드 호버 시 클래스 요약 툴팁 |
| MermaidPanel | shadcn Sheet — Mermaid 소스 코드 표시 \+ 클립보드 복사 |
| FlowLegend | 노드 색상 범례 (Form 유형별) |
| ExportButton | PNG 내보내기 (ReactFlow toImage) |

| 6.6  AI 챗봇  /chat |
| :---- |

| 컴포넌트 | 구현 내용 |
| :---- | :---- |
| ChatMessageList | 메시지 버블 목록 — 자동 스크롤 (useRef) |
| UserBubble | 우측 정렬 · 그라디언트 배경 |
| AssistantBubble | 좌측 정렬 · react-markdown 렌더링 · highlight.js 코드 블록 |
| SourceBadges | 파일명:라인 출처 뱃지 — 클릭 시 /docs 해당 문서로 이동 |
| ChatInput | 텍스트 입력 \+ Enter 전송 \+ 전송 버튼 \+ 저장소 컨텍스트 선택 |
| ExampleQuestions | 예시 질문 버튼 — 클릭 시 입력창 자동 입력 |
| StreamingIndicator | 응답 생성 중 점 애니메이션 |
| ClearHistoryButton | 대화 이력 초기화 |

# **7\. Zustand 전역 상태 설계**

## **7.1 repoStore  —  src/store/repoStore.ts**

interface RepoStore {

  repos:           Repo\[\]

  selectedRepoId:  number | null

  setSelectedRepo: (id: number) \=\> void

  addRepo:         (repo: Repo) \=\> void

  removeRepo:      (id: number) \=\> void

  updateRepo:      (id: number, patch: Partial\<Repo\>) \=\> void

}

## **7.2 analysisStore  —  src/store/analysisStore.ts**

interface AnalysisStore {

  activeJobId: string | null

  progress:    number               // 0–100

  logs:        AnalysisLog\[\]

  status:      'idle'|'running'|'done'|'error'

  startJob:    (jobId: string) \=\> void

  appendLog:   (log: AnalysisLog) \=\> void

  setProgress: (pct: number) \=\> void

  reset:       () \=\> void

}

## **7.3 chatStore  —  src/store/chatStore.ts**

interface ChatStore {

  messages:        ChatMessage\[\]

  contextRepoId:   number | null

  isStreaming:     boolean

  addMessage:      (msg: ChatMessage) \=\> void

  updateLastMsg:   (token: string) \=\> void   // 스트리밍 토큰 추가

  setStreaming:     (v: boolean) \=\> void

  setContextRepo:  (id: number | null) \=\> void

  clearHistory:    () \=\> void

}

# **8\. 3주 개발 플랜**

| WEEK 1  ·  기반 구조 \+ 저장소 관리 \+ 대시보드 |
| :---- |

## **Day 1–2  ·  프로젝트 초기 설정**

* npx create-next-app@latest \--typescript \--tailwind \--app \--src-dir

* shadcn/ui init — zinc 테마, CSS variables 다크모드

* Zustand · TanStack Query · Zod · Axios · Lucide · Framer Motion 설치

* tailwind.config.ts — 색상 토큰 정의 (teal · navy · muted 계열)

* Prettier \+ ESLint \+ Husky \+ lint-staged 설정

* src/lib/api/client.ts — Axios 인스턴스 \+ 토큰 인터셉터 \+ 에러 파싱

* src/app/(dashboard)/layout.tsx — Sidebar \+ Header 레이아웃 구현

* .env.local — NEXT\_PUBLIC\_API\_URL · NEXT\_PUBLIC\_WS\_URL

## **Day 3–4  ·  저장소 관리 기능**

* src/lib/schemas/repo.ts — Zod 스키마 (Repo · RepoCreate · RepoStatus)

* src/lib/api/repos.ts — GET / POST / DELETE / POST(test) 함수

* src/store/repoStore.ts — Zustand 스토어

* src/features/repos/ — RepoCard · RepoAddForm · DeleteConfirmModal

* RepoAddForm — URL 입력 · 인증방식 선택 · 연결 테스트 구현

* /repos 페이지 — TanStack Query로 저장소 목록 페칭

* 저장소 추가 · 삭제 낙관적 업데이트 구현

## **Day 5  ·  대시보드**

* src/lib/api/dashboard.ts — stats 엔드포인트 함수

* StatCards — count-up 애니메이션 (framer-motion)

* PipelineStatus — 단계별 진행률 바

* RecentDocsList · RepoSummaryList 컴포넌트

* TanStack Query로 대시보드 통계 페칭 \+ 30초 자동 갱신

| WEEK 2  ·  분석 실행 \+ 문서 브라우저 \+ 화면 흐름도 |
| :---- |

## **Day 6–7  ·  분석 실행**

* src/lib/schemas/analysis.ts — AnalysisJob · AnalysisLog Zod 스키마

* src/lib/api/analysis.ts — start · status · abort 함수

* src/hooks/useSSE.ts — EventSource 훅 (자동 재연결)

* src/store/analysisStore.ts — Zustand 분석 상태

* src/features/analysis/ — ModeSelector · OptionsPanel · LogViewer · AbortButton

* LogViewer — SSE 스트리밍 · 레벨별 색상 · 자동 스크롤 · 클리어

* AnalysisHistoryTable — 과거 실행 이력 (TanStack Query)

## **Day 8–9  ·  문서 브라우저**

* src/lib/schemas/doc.ts — DocMeta · DocDetail Zod 스키마

* src/lib/api/docs.ts — 목록 · 상세 · 다운로드 함수

* DocSearchBar — debounce 300ms · URL searchParams 동기화

* DocFilterBar — 저장소 · 유형 필터

* DocTable — TanStack Query 서버사이드 페이지네이션

* DocDetailSheet — shadcn Sheet · XmlPreview · EventHandlerTable

* highlight.js Syntax Highlight 코드 블록

## **Day 10  ·  화면 흐름도**

* reactflow 설치 — 커스텀 FormNode 정의

* src/lib/api/flow.ts — 흐름 그래프 데이터 함수

* FlowDiagram — 노드 \+ 엣지 렌더링 · 드래그 · 줌 · 미니맵

* 노드 클릭 → DocDetailSheet 연동

* MermaidPanel — shadcn Sheet · Mermaid 소스 \+ 복사 버튼

* PNG 내보내기 (ReactFlow toImage)

| WEEK 3  ·  AI 챗봇 \+ 테스트 \+ 배포 |
| :---- |

## **Day 11–12  ·  AI 챗봇**

* src/hooks/useChatStream.ts — WebSocket 훅 (토큰 스트리밍)

* src/store/chatStore.ts — Zustand 챗봇 상태 \+ localStorage persist

* ChatMessageList — 자동 스크롤 (useRef \+ scrollIntoView)

* AssistantBubble — react-markdown \+ highlight.js \+ SourceBadges

* SourceBadges — 파일:라인 뱃지 · 클릭 시 /docs 이동

* StreamingIndicator — 점 애니메이션

* ExampleQuestions — 예시 질문 버튼 모음

* RepoContext 드롭다운 — 질의 대상 저장소 선택

## **Day 13  ·  테스트**

* Jest \+ RTL — RepoAddForm · LogViewer · ChatInput 유닛 테스트

* TanStack Query mock — msw(Mock Service Worker) 연동

* Playwright E2E — 저장소 등록 → 분석 실행 → 문서 조회 시나리오

* Storybook 스토리 — 핵심 컴포넌트 독립 문서화

* Lighthouse — LCP ≤ 2.5s · CLS \< 0.1 · 성능 점수 ≥ 90

## **Day 14–15  ·  배포 준비**

* next.config.ts — 이미지 최적화 · 번들 분석 · 보안 헤더

* Dockerfile — multi-stage build (builder → runner)

* docker-compose.yml — frontend \+ fastapi \+ postgres 통합

* Nginx 리버스 프록시 설정 (사내 서버)

* .env.example 작성 — 필수 환경변수 문서화

* README.md — 로컬 실행 가이드 · 배포 절차

# **9\. Antigravity AI 전용 행동 지침**

|  | 안내  이 섹션의 내용을 .cursorrules 파일 또는 Cursor System Prompt에 그대로 사용하십시오. |
| :---- | :---- |

| 9.1  코드 생성 원칙 |
| :---- |

* 파일 최상단에 경로 주석 필수:  // src/features/repos/RepoCard.tsx

* 모든 Props 인터페이스를 파일 상단에 명시

* 한국어 주석 사용 (사용자 대면 텍스트 포함)

* TODO / FIXME 주석 금지 — 완성된 코드만 생성

* console.log 디버그 코드 금지

* Tailwind 클래스 조합은 항상 cn() 헬퍼 사용

* Skeleton UI \+ EmptyState \+ ErrorBoundary 반드시 구현

| 9.2  절대 금지 사항 |
| :---- |

| 금지 항목 | 대체 방법 |
| :---- | :---- |
| any 타입 | unknown \+ 타입 가드 / Zod infer\<\> |
| useEffect 데이터 페칭 | TanStack Query useQuery |
| 인라인 style={{ }} | Tailwind 클래스 / CSS Module |
| enum 키워드 | as const \+ 타입 추출 |
| 하드코딩 URL | src/constants/api.ts 상수 |
| Promise 중첩 | async/await |
| 페이지에 비즈니스 로직 | features/ 폴더 훅으로 분리 |
| 컴포넌트에서 직접 API 호출 | src/lib/api/ 함수 모듈 사용 |

| 9.3  커밋 메시지 규칙 (Conventional Commits) |
| :---- |

| 타입 | 사용 시점 및 예시 |
| :---- | :---- |
| feat | 신규 기능  —  feat: 저장소 등록 폼 구현 |
| fix | 버그 수정  —  fix: SSE 재연결 오류 수정 |
| refactor | 리팩토링  —  refactor: LogViewer 컴포넌트 분리 |
| style | 스타일 변경  —  style: 챗봇 버블 색상 통일 |
| test | 테스트 추가  —  test: RepoAddForm 유닛 테스트 |
| docs | 문서 수정  —  docs: API 연동 README 업데이트 |
| chore | 설정 변경  —  chore: Tailwind 색상 토큰 추가 |

| 9.4  PR 머지 전 체크리스트 |
| :---- |

* npx tsc \--noEmit — TypeScript 에러 0개

* npm run lint — ESLint 에러 0개

* npm run test — 유닛 테스트 전체 통과

* 로딩 상태 Skeleton UI 구현 확인

* 에러 상태 UI 구현 확인

* 빈 상태 EmptyState 구현 확인

* 모바일 반응형 확인 (min-width: 375px)

* 다크 모드 렌더링 확인

* 키보드 네비게이션 및 aria-label 확인

# **10\. 완료 기준 (Definition of Done)**

| 기능 영역 | 완료 기준 |
| :---- | :---- |
| 저장소 관리 | Git URL 등록 · 연결 테스트 · 동기화 · 삭제 전체 동작 |
| 분석 실행 | 전체/증분/XML 모드 실행 · SSE 실시간 로그 · 진행률 정확 표시 |
| 분석 이력 | 과거 실행 이력 목록 · 상태 · 소요시간 표시 |
| 문서 브라우저 | 검색/필터 · 페이지네이션 · 상세 보기 · XML 미리보기 |
| 화면 흐름도 | ReactFlow 시각화 · 노드 클릭 연동 · Mermaid 내보내기 · PNG 저장 |
| AI 챗봇 | WebSocket 스트리밍 · Markdown 렌더링 · 출처 뱃지 · 이력 유지 |
| 성능 | Lighthouse 90점 이상 · LCP ≤ 2.5s · TypeScript 에러 0 |
| 테스트 | 주요 컴포넌트 유닛 테스트 · E2E 핵심 시나리오 통과 |
| 배포 | Docker 빌드 성공 · 사내 서버 접근 · 환경변수 문서화 |

*— AutoDocs Project  ·  Antigravity AI Development Guide v1.0 —*
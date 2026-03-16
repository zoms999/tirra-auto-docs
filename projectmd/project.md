# Git WinForms C# 소스 분석 & 문서화 AI 개발 방법론

## 전체 아키텍처 개요

```
사내 Git 서버 → C# 소스 수집 → AI 분석 → 문서 생성 → 출력
```

---

## 1단계: 소스 수집 레이어

**Git 연동 방법**
- `GitPython` 으로 사내 Git 서버 HTTP/SSH 연결 및 클론/풀
- 마지막 분석 커밋 이후 변경된 파일만 감지 (diff 기반 증분 처리)
- 자동 제외 대상: `*.Designer.cs`, `bin/`, `obj/`, `*.resx`

**수집 대상**
- WinForms C# 소스 파일 (`.cs`)
- 기존 XML 주석 (`/// <summary>`)
- commit 히스토리 & 변경 메시지
- 솔루션/프로젝트 구조 (`.sln`, `.csproj`)

---

## 2단계: 전처리 & 청킹

```
.cs 파일 → 클래스/메서드/이벤트 단위 청킹 → 의존성 그래프 구성
```

- **C# AST 파싱**: `tree-sitter-c-sharp` 로 구조 추출
  - 클래스 / 메서드 / 프로퍼티 / 필드 추출
  - WinForms 전용 감지: `Form` 상속 클래스, `Button_Click` / `Form_Load` 이벤트 핸들러
  - `ShowDialog()` / `Show()` 호출로 Form 간 전환 관계 추출
  - `partial class` 병합 처리
- **의존성 분석**: Form 간 호출 관계, using 관계 맵핑
- **임베딩 생성**: 코드 청크 벡터화 → PostgreSQL(pgvector) 저장

---

## 3단계: AI 분석 엔진

### Gemini API 활용

```python
# 청크 타입별 전용 프롬프트 예시
prompts = {
    "form": """
        이 클래스는 WinForms Form입니다. 다음을 한국어로 설명하세요:
        1. 이 화면의 목적
        2. 사용자가 할 수 있는 동작
        3. 연결되는 다른 화면
        4. XML 주석(/// <summary>) 생성
        코드: {source_code}
    """,
    "event_handler": """
        이 메서드는 WinForms 이벤트 핸들러입니다:
        1. 트리거 조건 (어떤 동작에서 실행되는지)
        2. UI에서 일어나는 변화
        3. 사이드이펙트 (DB 저장, 화면 전환 등)
        코드: {source_code}
    """,
    "method": """
        다음 C# 메서드를 분석하여 문서화하세요:
        1. 메서드 목적
        2. 파라미터 설명
        3. 반환값
        4. 사용 예시
        코드: {source_code}
    """
}
```

### RAG 파이프라인 (Q&A 기능)

```
코드 청크 → PostgreSQL pgvector
                ↓
"이 버튼 클릭하면 어디로 가?" → 유사 코드 검색 → Gemini에 컨텍스트 전달 → 답변
```

---

## 4단계: 문서 생성 전략

| 문서 유형 | 생성 방법 | 출력 형식 |
|---|---|---|
| API 문서 | 메서드/클래스 단위 분석 | Markdown |
| 화면 흐름도 | ShowDialog() 호출 추적 | Mermaid flowchart |
| 클래스 다이어그램 | Form 상속/관계 분석 | Mermaid classDiagram |
| XML 주석 | 원본 .cs 파일에 자동 삽입 | `/// <summary>` |
| 변경 이력 | commit diff 분석 | Changelog |

---

## 5단계: 자동화 파이프라인

```
사내 Git Push
      ↓
Webhook 또는 스케줄러 (APScheduler)
      ↓
변경된 .cs 파일만 감지
      ↓
tree-sitter 파싱 → Gemini 분석
      ↓
문서 자동 업데이트 (docs/ 폴더)
      ↓
MkDocs 빌드 → 사내 문서 서버 배포
```

---

## 추천 기술 스택

| 영역 | 도구 |
|---|---|
| 개발 언어 | Python 3.11+ |
| AI/LLM | Gemini API (`gemini-1.5-pro`) |
| 오케스트레이션 | LangChain |
| Vector DB | PostgreSQL + pgvector |
| C# 코드 파싱 | tree-sitter-c-sharp |
| Git 연동 | GitPython |
| 문서 출력 | MkDocs |
| 스케줄러 | APScheduler |

---

## 구현 우선순위 로드맵

**Phase 1 (2~3주)** — MVP
- 사내 Git 연결 + `.cs` 파일 수집
- tree-sitter로 C# 클래스/메서드 파싱
- Gemini API로 메서드 단위 문서 자동 생성
- Markdown 출력

**Phase 2 (1~2개월)** — 확장
- WinForms Form 흐름도 자동 생성 (Mermaid)
- RAG 기반 Q&A ("이 버튼 누르면 어떤 화면 나와?")
- 원본 `.cs` 파일에 XML 주석 자동 삽입
- PostgreSQL pgvector 임베딩 저장

**Phase 3 (3개월+)** — 고도화
- 증분 업데이트 최적화 (변경 파일만 재분석)
- 멀티 레포 지원
- 사내 Confluence 자동 업로드
- 문서 품질 피드백 루프
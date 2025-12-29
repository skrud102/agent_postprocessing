# 프로젝트명: Postgres 기반 상담 로그 자동 후처리 Agent PoC (CrewAI)

## 1. 목표
- Postgres에 저장된 상담 로그(support_logs)를 자동으로 읽어 후처리하고 결과(support_log_analysis)를 저장한다.
- 중복 처리 방지(멀티 워커), 재시도, 실패 기록을 지원한다.

## 2. 테이블
### support_logs
- id uuid pk
- raw_text text
- source text nullable
- created_at timestamptz default now()
- status text default 'NEW' (NEW|PROCESSING|DONE|FAILED)
- attempts int default 0
- last_error text nullable
- processing_started_at timestamptz nullable
- processed_at timestamptz nullable

인덱스:
- (status, created_at)

### support_log_analysis
- id uuid pk
- log_id uuid fk unique
- summary text
- category text
- confidence float
- severity text
- severity_reason text
- product_matches jsonb
- rag_snippets jsonb
- draft_reply_customer text
- next_actions jsonb
- routing_recommendation jsonb
- red_flags jsonb
- clarifying_questions jsonb
- created_at timestamptz default now()

## 3. 실행 방식
- worker 실행: `python -m app.worker`
- mode:
  - once: 1회 배치 처리
  - loop: N초마다 반복 처리
- batch_size 기본 10

## 4. 동시성(중복처리 방지)
- claim 로직은 반드시 Postgres row-lock 기반으로 구현:
  - SELECT ... FOR UPDATE SKIP LOCKED
- 워커 여러 개가 동시에 돌아도 서로 다른 row만 가져간다.

## 5. Phase 1 (MVP)
- CrewAI 없이 LLM 1-call로 결과 JSON 생성
- support_log_analysis 저장
- support_logs status DONE 업데이트

## 6. Phase 2 (확장)
- CrewAI agents/tasks/crew로 분해
- (옵션) products/manual_chunks/RAG 연동

## 7. API는 선택
- PoC 1차는 UI 없이 worker만으로 동작
- 필요 시 FastAPI를 붙여 조회/재처리 엔드포인트 추가

## 8. 환경변수(.env)
- DATABASE_URL=postgresql+psycopg://user:pass@host:5432/db
- OPENAI_API_KEY=...
- WORKER_MODE=once|loop
- BATCH_SIZE=10
- LOOP_SLEEP_SEC=60
- MAX_ATTEMPTS=3

## 9. 리포 구조
- app/
  - config.py
  - db/
    - session.py
    - models.py
    - repositories.py
  - services/
    - llm_service.py
  - worker.py
- README.md

## 10. Cursor 작업 지시문
너는 시니어 백엔드 엔지니어다. 이 PRD를 기반으로 PoC 코드를 생성해라.
요구사항:
- Python 3.11
- Poetry 사용
- SQLAlchemy 2.x + psycopg3 사용
- DB 테이블 생성 SQL 포함
- claim 로직은 FOR UPDATE SKIP LOCKED로 구현
- Phase1: LLM 1-call 결과를 pydantic 스키마로 강제하고 DB에 저장
- 상태 전이: NEW -> PROCESSING -> DONE, 실패 시 FAILED/재시도
- README에 실행 방법, env 설정, 테스트 데이터 삽입 SQL, worker 실행 예시 작성
산출물:
- 파일 단위로 코드 제시

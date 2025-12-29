# Postgres 기반 상담 로그 자동 후처리 Agent PoC

CrewAI를 사용한 상담 로그 자동 분석 및 후처리 시스템입니다.

## 프로젝트 개요

Postgres에 저장된 상담 로그(`support_logs`)를 자동으로 읽어 LLM으로 분석하고, 결과(`support_log_analysis`)를 저장하는 워커 기반 시스템입니다.

### 주요 기능

- **멀티 워커 지원**: `FOR UPDATE SKIP LOCKED`를 사용한 중복 처리 방지
- **재시도 메커니즘**: 실패 시 자동 재시도 (최대 시도 횟수 설정 가능)
- **상태 관리**: NEW → PROCESSING → DONE / FAILED 상태 전이
- **Phase 1 (MVP)**: LLM 1-call로 분석 결과 생성 및 저장

## 사전 요구사항

- Python 3.9 이상
- Poetry (의존성 관리 도구)
- PostgreSQL (실제 DB 연결 시)
- OpenAI API Key

## 설치 방법

### 1. Poetry로 의존성 설치

```bash
poetry install
```

### 2. 가상환경 활성화

```bash
poetry shell
```

또는 Poetry를 통해 명령어 실행:
```bash
poetry run python -m app.worker
```

## 환경변수 설정

`.env` 파일을 생성하고 다음 변수들을 설정하세요:

```bash
# Database (실제 DB 연결 시)
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/dbname

# OpenAI
OPENAI_API_KEY=your-openai-api-key-here

# Worker 설정
WORKER_MODE=once          # once 또는 loop
BATCH_SIZE=10            # 한 번에 처리할 로그 개수
LOOP_SLEEP_SEC=60        # loop 모드일 때 대기 시간 (초)
MAX_ATTEMPTS=3           # 최대 재시도 횟수
```

## 데이터베이스 설정

### 1. 테이블 생성

실제 PostgreSQL에 연결한 후, `sql/create_tables.sql` 파일의 SQL을 실행하세요:

```bash
psql -U username -d dbname -f sql/create_tables.sql
```

또는 Python으로 생성:

```python
from app.db.session import init_db
init_db()
```

### 2. 테스트 데이터 삽입

테스트를 위해 `sql/insert_test_data.sql` 파일의 SQL을 실행하세요:

```bash
psql -U username -d dbname -f sql/insert_test_data.sql
```

## 워커 실행

### Once 모드 (1회 실행)

```bash
# 환경변수 설정
export WORKER_MODE=once

# 실행
poetry run python -m app.worker
# 또는
poetry run python -m app
```

### Loop 모드 (반복 실행)

```bash
# 환경변수 설정
export WORKER_MODE=loop
export LOOP_SLEEP_SEC=60

# 실행
poetry run python -m app.worker
```

## 프로젝트 구조

```
app/
├── __init__.py
├── __main__.py          # python -m app 진입점
├── config.py            # 환경변수 설정
├── worker.py            # 워커 메인 로직
├── db/
│   ├── __init__.py
│   ├── models.py        # SQLAlchemy 모델
│   ├── session.py        # DB 세션 관리
│   └── repositories.py  # 데이터 접근 로직
└── services/
    ├── __init__.py
    └── llm_service.py    # LLM 서비스
sql/
├── create_tables.sql     # 테이블 생성 SQL
└── insert_test_data.sql  # 테스트 데이터 삽입 SQL
```

## 주요 구현 사항

### 1. 중복 처리 방지

`db/repositories.py`의 `claim_logs_for_processing()` 메서드에서 `FOR UPDATE SKIP LOCKED`를 사용하여 여러 워커가 동시에 실행되어도 서로 다른 row를 처리합니다.

### 2. 상태 전이

- **NEW**: 새로 생성된 로그
- **PROCESSING**: 처리 중 (claim된 상태)
- **DONE**: 처리 완료
- **FAILED**: 처리 실패 (MAX_ATTEMPTS 초과 시)

### 3. LLM 분석 결과

`services/llm_service.py`에서 OpenAI API를 호출하고, Pydantic 스키마로 검증하여 구조화된 결과를 반환합니다.

## 개발 참고사항

### 인터페이스 중심 설계

현재 코드는 실제 DB 연결 없이도 구조를 확인할 수 있도록 작성되었습니다. 실제 DB 연결 시:

1. `.env`에 올바른 `DATABASE_URL` 설정
2. `sql/create_tables.sql` 실행 또는 `init_db()` 호출
3. 워커 실행

### 테스트

실제 DB 없이 코드 구조를 확인하려면:

```python
from app.db.models import SupportLog, SupportLogAnalysis
from app.db.repositories import SupportLogRepository
# 모델 및 인터페이스 확인
```

## Poetry 주요 명령어

```bash
# 의존성 추가
poetry add package-name

# 개발 의존성 추가
poetry add --group dev package-name

# 의존성 업데이트
poetry update

# 의존성 목록 확인
poetry show
```

## 참고사항

- `.env` 파일은 Git에 커밋되지 않습니다 (`.gitignore`에 포함됨)
- `poetry.lock` 파일은 Git에 커밋해야 합니다
- SQL 스크립트는 `sql/` 디렉토리에 분리되어 있어 필요 시 수정 가능합니다

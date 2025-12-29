-- 테이블 생성 SQL
-- PostgreSQL용

-- support_logs 테이블
CREATE TABLE IF NOT EXISTS support_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    raw_text TEXT NOT NULL,
    source VARCHAR(255),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    status VARCHAR(20) NOT NULL DEFAULT 'NEW',
    attempts INTEGER NOT NULL DEFAULT 0,
    last_error TEXT,
    processing_started_at TIMESTAMPTZ,
    processed_at TIMESTAMPTZ,
    CONSTRAINT check_support_logs_status 
        CHECK (status IN ('NEW', 'PROCESSING', 'DONE', 'FAILED'))
);

-- 인덱스 생성
CREATE INDEX IF NOT EXISTS idx_support_logs_status_created 
    ON support_logs(status, created_at);

-- support_log_analysis 테이블
CREATE TABLE IF NOT EXISTS support_log_analysis (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    log_id UUID NOT NULL UNIQUE,
    summary TEXT NOT NULL,
    category VARCHAR(100) NOT NULL,
    confidence FLOAT NOT NULL,
    severity VARCHAR(50) NOT NULL,
    severity_reason TEXT NOT NULL,
    product_matches JSONB,
    rag_snippets JSONB,
    draft_reply_customer TEXT,
    next_actions JSONB,
    routing_recommendation JSONB,
    red_flags JSONB,
    clarifying_questions JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT fk_support_log_analysis_log_id 
        FOREIGN KEY (log_id) 
        REFERENCES support_logs(id) 
        ON DELETE CASCADE
);

-- 인덱스 생성
CREATE INDEX IF NOT EXISTS idx_support_log_analysis_log_id 
    ON support_log_analysis(log_id);


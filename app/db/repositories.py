"""데이터 접근 레이어 - Repository 패턴"""
from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.orm import Session, selectinload

from app.db.models import SupportLog, SupportLogAnalysis
from app.config import config


class SupportLogRepository:
    """SupportLog 데이터 접근"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def claim_logs_for_processing(
        self, 
        batch_size: int = None
    ) -> List[SupportLog]:
        """
        처리할 로그를 claim (FOR UPDATE SKIP LOCKED)
        
        여러 워커가 동시에 실행되어도 서로 다른 row를 가져감
        """
        batch_size = batch_size or config.BATCH_SIZE
        
        # FOR UPDATE SKIP LOCKED로 row-level lock
        # 이미 다른 워커가 처리 중인 row는 건너뜀
        stmt = (
            select(SupportLog)
            .where(SupportLog.status == "NEW")
            .where(SupportLog.attempts < config.MAX_ATTEMPTS)
            .order_by(SupportLog.created_at.asc())
            .limit(batch_size)
            .with_for_update(skip_locked=True)
        )
        
        result = self.db.execute(stmt)
        logs = result.scalars().all()
        
        # 상태를 PROCESSING으로 변경
        if logs:
            log_ids = [log.id for log in logs]
            self.db.execute(
                update(SupportLog)
                .where(SupportLog.id.in_(log_ids))
                .values(
                    status="PROCESSING",
                    processing_started_at=datetime.now(timezone.utc)
                )
            )
            self.db.commit()
        
        return logs
    
    def mark_as_done(self, log_id: UUID) -> None:
        """로그를 DONE 상태로 변경"""
        self.db.execute(
            update(SupportLog)
            .where(SupportLog.id == log_id)
            .values(
                status="DONE",
                processed_at=datetime.utcnow()
            )
        )
        self.db.commit()
    
    def mark_as_failed(
        self, 
        log_id: UUID, 
        error_message: str
    ) -> None:
        """로그를 FAILED 상태로 변경 및 에러 기록"""
        # 현재 attempts 조회
        log = self.db.get(SupportLog, log_id)
        if not log:
            return
        
        new_attempts = log.attempts + 1
        
        # MAX_ATTEMPTS 초과 시 FAILED, 아니면 NEW로 복귀 (재시도 가능)
        new_status = "FAILED" if new_attempts >= config.MAX_ATTEMPTS else "NEW"
        
        self.db.execute(
            update(SupportLog)
            .where(SupportLog.id == log_id)
            .values(
                status=new_status,
                attempts=new_attempts,
                last_error=error_message,
                processing_started_at=None  # 재시도를 위해 초기화
            )
        )
        self.db.commit()
    
    def get_by_id(self, log_id: UUID) -> Optional[SupportLog]:
        """ID로 로그 조회"""
        return self.db.get(SupportLog, log_id)


class SupportLogAnalysisRepository:
    """SupportLogAnalysis 데이터 접근"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, analysis_data: dict) -> SupportLogAnalysis:
        """분석 결과 생성"""
        analysis = SupportLogAnalysis(**analysis_data)
        self.db.add(analysis)
        self.db.commit()
        self.db.refresh(analysis)
        return analysis
    
    def get_by_log_id(self, log_id: UUID) -> Optional[SupportLogAnalysis]:
        """log_id로 분석 결과 조회"""
        stmt = (
            select(SupportLogAnalysis)
            .where(SupportLogAnalysis.log_id == log_id)
        )
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()


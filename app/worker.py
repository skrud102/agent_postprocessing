"""워커 메인 로직 - 상담 로그 자동 처리"""
import time
import logging
from typing import Optional
from uuid import UUID

from app.config import config
from app.db.session import SessionLocal
from app.db.repositories import (
    SupportLogRepository,
    SupportLogAnalysisRepository
)
from app.services.llm_service import LLMService

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class Worker:
    """상담 로그 처리 워커"""
    
    def __init__(self):
        self.llm_service = LLMService()
        config.validate()
    
    def process_batch(self) -> int:
        """
        배치 처리 (1회)
        
        Returns:
            처리된 로그 개수
        """
        logger.info("배치 처리 시작")
        
        db = SessionLocal()
        try:
            log_repo = SupportLogRepository(db)
            analysis_repo = SupportLogAnalysisRepository(db)
            
            # 처리할 로그 claim (FOR UPDATE SKIP LOCKED)
            logs = log_repo.claim_logs_for_processing()
            
            if not logs:
                logger.info("처리할 로그가 없습니다.")
                return 0
            
            logger.info(f"{len(logs)}개의 로그를 claim했습니다.")
            
            processed_count = 0
            
            for log in logs:
                try:
                    logger.info(f"로그 처리 시작: {log.id}")
                    
                    # LLM으로 분석
                    analysis_result = self.llm_service.analyze_support_log(log.raw_text)
                    
                    # 분석 결과를 DB에 저장
                    analysis_data = {
                        "log_id": log.id,
                        "summary": analysis_result.summary,
                        "category": analysis_result.category,
                        "confidence": analysis_result.confidence,
                        "severity": analysis_result.severity,
                        "severity_reason": analysis_result.severity_reason,
                        "product_matches": analysis_result.product_matches,
                        "rag_snippets": analysis_result.rag_snippets,
                        "draft_reply_customer": analysis_result.draft_reply_customer,
                        "next_actions": analysis_result.next_actions,
                        "routing_recommendation": analysis_result.routing_recommendation,
                        "red_flags": analysis_result.red_flags,
                        "clarifying_questions": analysis_result.clarifying_questions,
                    }
                    
                    analysis_repo.create(analysis_data)
                    
                    # 로그 상태를 DONE으로 변경
                    log_repo.mark_as_done(log.id)
                    
                    logger.info(f"로그 처리 완료: {log.id}")
                    processed_count += 1
                    
                except Exception as e:
                    logger.error(f"로그 처리 실패: {log.id}, 에러: {str(e)}", exc_info=True)
                    
                    # 실패 처리
                    log_repo.mark_as_failed(log.id, str(e))
            
            logger.info(f"배치 처리 완료: {processed_count}/{len(logs)} 성공")
            return processed_count
        finally:
            db.close()
    
    def run_once(self) -> None:
        """1회 실행"""
        logger.info("워커 실행 (once 모드)")
        self.process_batch()
    
    def run_loop(self) -> None:
        """반복 실행"""
        logger.info(f"워커 실행 (loop 모드, {config.LOOP_SLEEP_SEC}초 간격)")
        
        while True:
            try:
                self.process_batch()
                logger.info(f"{config.LOOP_SLEEP_SEC}초 대기 중...")
                time.sleep(config.LOOP_SLEEP_SEC)
            except KeyboardInterrupt:
                logger.info("워커 종료 요청")
                break
            except Exception as e:
                logger.error(f"워커 실행 중 오류: {str(e)}", exc_info=True)
                logger.info(f"{config.LOOP_SLEEP_SEC}초 후 재시도...")
                time.sleep(config.LOOP_SLEEP_SEC)
    
    def run(self) -> None:
        """워커 실행 (모드에 따라)"""
        if config.WORKER_MODE == "once":
            self.run_once()
        elif config.WORKER_MODE == "loop":
            self.run_loop()
        else:
            raise ValueError(f"지원하지 않는 WORKER_MODE: {config.WORKER_MODE}")


def main():
    """워커 실행 진입점"""
    worker = Worker()
    worker.run()


if __name__ == "__main__":
    main()


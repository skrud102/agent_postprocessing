"""데이터베이스 세션 관리"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import NullPool

from app.config import config
from app.db.models import Base


# Engine 생성 (인터페이스 중심이므로 실제 연결은 나중에)
engine = create_engine(
    config.DATABASE_URL,
    poolclass=NullPool,  # PoC 단계에서는 풀링 불필요
    echo=False,  # SQL 로그 출력 여부
    future=True
)

# Session factory
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    class_=Session
)


def get_db() -> Session:
    """
    DB 세션 생성 (컨텍스트 매니저)
    
    Usage:
        with get_db() as db:
            # DB 작업
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """테이블 생성 (실제 DB 연결 시 사용)"""
    Base.metadata.create_all(bind=engine)


def drop_db() -> None:
    """테이블 삭제 (개발/테스트용)"""
    Base.metadata.drop_all(bind=engine)


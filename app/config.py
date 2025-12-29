"""환경변수 설정 관리"""
import os
from typing import Literal
from dotenv import load_dotenv

load_dotenv()


class Config:
    """애플리케이션 설정"""
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://user:pass@localhost:5432/dbname"
    )
    
    # OpenAI
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    
    # Worker 설정
    WORKER_MODE: Literal["once", "loop"] = os.getenv("WORKER_MODE", "once")
    BATCH_SIZE: int = int(os.getenv("BATCH_SIZE", "10"))
    LOOP_SLEEP_SEC: int = int(os.getenv("LOOP_SLEEP_SEC", "60"))
    MAX_ATTEMPTS: int = int(os.getenv("MAX_ATTEMPTS", "3"))
    
    @classmethod
    def validate(cls) -> None:
        """필수 환경변수 검증"""
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY가 설정되지 않았습니다.")
        if not cls.DATABASE_URL or cls.DATABASE_URL.startswith("postgresql+psycopg://user:pass"):
            raise ValueError("DATABASE_URL이 올바르게 설정되지 않았습니다.")


config = Config()


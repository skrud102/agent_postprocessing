"""워커 실행 진입점 (python -m app.worker 대신 python -m app)"""
from app.worker import main

if __name__ == "__main__":
    main()


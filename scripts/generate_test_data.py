"""테스트 데이터 생성 스크립트"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python path에 추가
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from uuid import uuid4
from datetime import datetime, timezone

from app.db.session import SessionLocal, init_db
from app.db.models import SupportLog
from app.config import config


def generate_test_data(num_logs: int = 20) -> None:
    """테스트 데이터 생성"""
    
    # DB 초기화 (테이블 생성)
    try:
        init_db()
        print("✅ 테이블 생성 완료")
    except Exception as e:
        print(f"⚠️  테이블 생성 중 오류 (이미 존재할 수 있음): {e}")
    
    db = SessionLocal()
    
    try:
        # 기존 데이터 확인
        existing_count = db.query(SupportLog).count()
        if existing_count > 0:
            print(f"⚠️  기존 데이터 {existing_count}개가 있습니다.")
            response = input("계속하시겠습니까? (y/n): ")
            if response.lower() != 'y':
                print("취소되었습니다.")
                return
        
        # 테스트 데이터 생성
        test_logs = [
            {
                "raw_text": """고객: 안녕하세요. 제품이 작동하지 않아요.
상담사: 어떤 증상인가요?
고객: 화면이 깜빡거리고 꺼져요.
상담사: 언제부터 시작되었나요?
고객: 어제부터요. 갑자기 시작되었어요.""",
                "source": "web_chat",
                "status": "NEW"
            },
            {
                "raw_text": "환불 요청합니다. 제품이 설명과 다릅니다. 사진도 보내드릴게요.",
                "source": "email",
                "status": "NEW"
            },
            {
                "raw_text": """기능 추가 요청: 다크 모드 지원해주세요.
현재 화면이 너무 밝아서 눈이 아파요.""",
                "source": "web_chat",
                "status": "NEW"
            },
            {
                "raw_text": """고객: 결제가 안 돼요.
상담사: 어떤 오류 메시지가 나오나요?
고객: "결제 실패"라고만 나와요.
상담사: 카드 정보를 확인해주세요.
고객: 확인했는데 문제없어요.""",
                "source": "phone",
                "status": "NEW"
            },
            {
                "raw_text": "로그인이 안 됩니다. 비밀번호를 잊어버렸어요. 비밀번호 재설정도 안 돼요.",
                "source": "web_chat",
                "status": "NEW"
            },
            {
                "raw_text": """배송 문의: 주문한 지 일주일이 지났는데 아직 배송이 안 왔어요.
주문번호: ORD-12345
언제 배송되나요?""",
                "source": "web_chat",
                "status": "NEW"
            },
            {
                "raw_text": """제품 불량 신고: 새로 받은 제품이 작동하지 않아요.
박스는 정상이었는데 제품 자체에 문제가 있는 것 같아요.
교환 또는 환불 부탁드립니다.""",
                "source": "email",
                "status": "NEW"
            },
            {
                "raw_text": """기술 지원 요청: API 연동 중 오류가 발생했어요.
에러 코드: 500 Internal Server Error
언제부터인지: 오늘 오후 2시부터
영향받는 기능: 결제 프로세스""",
                "source": "web_chat",
                "status": "NEW"
            },
            {
                "raw_text": "가격 문의: 현재 할인 이벤트가 언제까지인가요? 다음 달에도 할인되나요?",
                "source": "web_chat",
                "status": "NEW"
            },
            {
                "raw_text": """계정 문제: 다른 기기에서 로그인하려고 하는데 인증 코드가 오지 않아요.
이메일도 확인했는데 스팸함에도 없어요.""",
                "source": "phone",
                "status": "NEW"
            },
            {
                "raw_text": """서비스 불만: 고객 서비스 응답이 너무 느려요.
문의한 지 3일이 지났는데 아직 답변이 없어요.
이런 식으로는 서비스를 이용하기 어려워요.""",
                "source": "email",
                "status": "NEW"
            },
            {
                "raw_text": """기능 요청: 모바일 앱에 알림 기능을 추가해주세요.
중요한 업데이트를 놓치는 경우가 많아요.""",
                "source": "web_chat",
                "status": "NEW"
            },
            {
                "raw_text": """환불 요청: 주문을 취소했는데 환불이 아직 안 들어왔어요.
취소한 지 5일이 지났는데 카드사에 문의하니 아직 승인 취소가 안 됐다고 하네요.""",
                "source": "web_chat",
                "status": "NEW"
            },
            {
                "raw_text": """제품 사용법 문의: 매뉴얼을 봐도 이해가 안 가요.
특히 설정 부분이 복잡해서 도움이 필요해요.
화상 통화로 설명해주실 수 있나요?""",
                "source": "phone",
                "status": "NEW"
            },
            {
                "raw_text": "버그 리포트: 검색 기능에서 한글로 검색하면 결과가 안 나와요. 영어로는 정상 작동합니다.",
                "source": "web_chat",
                "status": "NEW"
            },
            {
                "raw_text": """서비스 개선 제안: 체크아웃 프로세스가 너무 복잡해요.
단계가 많아서 고객들이 중간에 포기하는 경우가 많을 것 같아요.
간소화해주시면 좋겠어요.""",
                "source": "email",
                "status": "NEW"
            },
            {
                "raw_text": """긴급 문제: 오늘 아침부터 전체 시스템이 느려요.
페이지 로딩이 10초 이상 걸려요.
다른 고객들도 같은 문제를 겪고 있나요?""",
                "source": "web_chat",
                "status": "NEW"
            },
            {
                "raw_text": """계정 복구 요청: 해킹당한 것 같아요.
비밀번호가 변경되었는데 제가 변경한 게 아니에요.
계정을 복구하고 싶어요.""",
                "source": "phone",
                "status": "NEW"
            },
            {
                "raw_text": """제품 비교 문의: A 제품과 B 제품의 차이점이 뭔가요?
어떤 제품이 제 상황에 더 적합할까요?
예산은 제한이 있어서 신중하게 선택하고 싶어요.""",
                "source": "web_chat",
                "status": "NEW"
            },
            {
                "raw_text": """불만 접수: 상담사가 무례하게 대했어요.
제 질문에 제대로 답변도 안 해주고 태도가 불친절했어요.
이런 일이 다시 발생하지 않도록 조치해주세요.""",
                "source": "email",
                "status": "NEW"
            }
        ]
        
        # 요청한 개수만큼 생성 (기존 데이터 반복 사용)
        logs_to_create = []
        for i in range(num_logs):
            log_data = test_logs[i % len(test_logs)].copy()
            log_data["id"] = uuid4()
            logs_to_create.append(SupportLog(**log_data))
        
        db.add_all(logs_to_create)
        db.commit()
        
        print(f"✅ 테스트 데이터 {len(logs_to_create)}개 생성 완료!")
        print(f"   - NEW 상태: {len([l for l in logs_to_create if l.status == 'NEW'])}개")
        
    except Exception as e:
        db.rollback()
        print(f"❌ 오류 발생: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="테스트 데이터 생성")
    parser.add_argument(
        "--num",
        type=int,
        default=20,
        help="생성할 로그 개수 (기본값: 20)"
    )
    
    args = parser.parse_args()
    
    print(f"테스트 데이터 생성 시작 (개수: {args.num})...")
    print(f"Database URL: {config.DATABASE_URL}")
    print()
    
    try:
        generate_test_data(args.num)
    except Exception as e:
        print(f"❌ 실패: {e}")
        sys.exit(1)


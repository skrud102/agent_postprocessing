-- 테스트 데이터 삽입 SQL
-- 실제 사용 시 필요에 따라 수정하세요

-- support_logs 테스트 데이터
INSERT INTO support_logs (id, raw_text, source, status) VALUES
(
    gen_random_uuid(),
    '고객: 안녕하세요. 제품이 작동하지 않아요.
상담사: 어떤 증상인가요?
고객: 화면이 깜빡거리고 꺼져요.
상담사: 언제부터 시작되었나요?
고객: 어제부터요.',
    'web_chat',
    'NEW'
),
(
    gen_random_uuid(),
    '환불 요청합니다. 제품이 설명과 다릅니다.',
    'email',
    'NEW'
),
(
    gen_random_uuid(),
    '기능 추가 요청: 다크 모드 지원해주세요.',
    'web_chat',
    'NEW'
),
(
    gen_random_uuid(),
    '고객: 결제가 안 돼요.
상담사: 어떤 오류 메시지가 나오나요?
고객: "결제 실패"라고만 나와요.
상담사: 카드 정보를 확인해주세요.',
    'phone',
    'NEW'
),
(
    gen_random_uuid(),
    '로그인이 안 됩니다. 비밀번호를 잊어버렸어요.',
    'web_chat',
    'NEW'
)
ON CONFLICT DO NOTHING;

-- 더 많은 테스트 데이터가 필요하면 위 형식으로 추가하세요


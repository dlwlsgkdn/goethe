#!/bin/sh
# Goethe 프로토타입의 모든 명령을 순서대로 실행한다. Python 3.9 이상, 추가 설치 없음.
cd "$(dirname "$0")" || exit 1
rm -f .goethe-evidence.json

step() {
  echo
  echo "════════════════════════════════════════════════════════════════════"
  echo "$1"
  echo "\$ python3 goethe.py $2"
  echo "════════════════════════════════════════════════════════════════════"
  python3 goethe.py $2
  echo "(종료 코드 $?)"
}

step "1. 진술 검사: 닫힘, 유한 범위 탐색, 행별 시나리오, 예시"        "check place_order.goethe"
step "2. 11행을 지운 진술: 빈칸과 거기에 도달하는 시나리오를 찾습니다"     "check place_order_missing_row.goethe"
step "3. 올바른 구현을 진술과 대조"                                    "test place_order.goethe --impl order_service.py"
step "4. 버그가 있는 구현을 진술과 대조: 가장 짧은 반례를 보여줍니다"      "test place_order.goethe --impl order_service_buggy.py"
step "5. 판별 질문: 진술의 변이 중 사람이 답해야 하는 것만 남깁니다"       "questions place_order.goethe"
step "6. 의미 diff: 늦은 승인을 무시하도록 바꾼 변경본"                 "diff place_order.goethe place_order_v2.goethe"
step "7. 운영 로그 감시: 정상 로그"                                    "monitor place_order.goethe log_ok.jsonl"
step "8. 운영 로그 감시: 타임아웃이 늦게 발화하고 가정이 깨진 로그"      "monitor place_order.goethe log_late.jsonl"
step "9. 감사 보고: 문장별 요구 증거와 달성 증거"                       "audit place_order.goethe"

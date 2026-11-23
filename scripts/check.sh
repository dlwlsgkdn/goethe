#!/bin/sh
# 저장소의 검사를 로컬에서 한 번에 돌린다. 쓰는 법은 scripts/check.py 의 머리글과
#   sh scripts/check.sh --help
# 에 있다. 빠른 검사가 기본이고, PR을 올리기 전에는 --full 을 돌린다.
# 인터프리터는 GOETHE_CHECK_PYTHON 으로 바꿀 수 있다(기본 python3, Python 3.9 이상).
here=$(cd "$(dirname "$0")" && pwd) || exit 2
py=${GOETHE_CHECK_PYTHON:-python3}
if ! command -v "$py" >/dev/null 2>&1; then
  echo "오류: $py 를 찾지 못했습니다. Python 3.9 이상이 필요합니다(GOETHE_CHECK_PYTHON)." >&2
  exit 2
fi
exec "$py" "$here/check.py" "$@"

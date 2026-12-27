#!/bin/sh
# 저장소의 검사를 로컬에서 한 번에 돌린다. 쓰는 법은 scripts/check.py 의 머리글과
#   sh scripts/check.sh --help
# 에 있다. 빠른 검사가 기본이고, PR을 올리기 전에는 --changed 와 고친 곳의 시험을 돌린다.
#
# 검사는 Python 3.14 하나로 돈다(goethe-lang 의 결정 373). 기본 python3 가 다른 판이어도 되게 3.14 를 이 차례로 찾는다:
# PATH 의 python3.14, ~/.local/bin/python3.14(uv 가 두는 자리), PATH 의 python3 와 python, uv 가 아는 자리. 다른 자리에
# 있으면 GOETHE_CHECK_PYTHON 에 그 경로를 준다. 찾지 못하면 건너뛰지 않고 2 로 멈춘다. 판이 하나뿐이라, 건너뛰면 아무것도
# 보지 않은 검사가 통과로 끝나기 때문이다.
want=3.14
here=$(cd "$(dirname "$0")" && pwd) || exit 2

version_of() {
  "$1" -c 'import sys; print("%d.%d" % sys.version_info[:2])' </dev/null 2>/dev/null
}

if [ -n "${GOETHE_CHECK_PYTHON:-}" ]; then
  got=$(version_of "$GOETHE_CHECK_PYTHON")
  if [ "$got" = "$want" ]; then exec "$GOETHE_CHECK_PYTHON" "$here/check.py" "$@"; fi
  echo "오류: GOETHE_CHECK_PYTHON 이 가리키는 $GOETHE_CHECK_PYTHON 는 Python $want 가 아닙니다(${got:-돌지 않음}). 검사를 하나도 돌리지 않았습니다." >&2
  echo "Python $want 의 경로로 고치거나 이 변수를 지우십시오. $want 가 없으면 다음으로 들입니다." >&2
  echo "  uv python install $want" >&2
  exit 2
fi

for py in "python$want" "${HOME:-}/.local/bin/python$want" python3 python; do
  if [ "$(version_of "$py")" = "$want" ]; then exec "$py" "$here/check.py" "$@"; fi
done
py=$(uv python find "$want" 2>/dev/null)
if [ -n "$py" ] && [ "$(version_of "$py")" = "$want" ]; then exec "$py" "$here/check.py" "$@"; fi

got=$(version_of python3)
cat >&2 <<END
오류: Python $want 를 찾지 못했습니다(지금의 python3 는 ${got:-없음}). 검사를 하나도 돌리지 않았습니다.
다음으로 들인 뒤 다시 돌리십시오.
  uv python install $want
uv 말고 다른 방법으로 들였거나 다른 자리에 있으면 그 경로를 GOETHE_CHECK_PYTHON 으로 주십시오.
END
exit 2

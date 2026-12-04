# 간단한 기능 14개의 실측 자료 (C-36, 2026-12-04)

간단한 프로그램 기능 14개를 그날 `main`(goethe-lang 0.2.30, 커밋 `8d359b9`)의 문법으로 써서 그 검사기로 돌린 실험의 자료입니다. 결과와 판정은 평가 문서 [`../../docs/reviews/2026-12-04-simple-features.md`](../../docs/reviews/2026-12-04-simple-features.md)에 있습니다.

## 위상

**실험 자료이고 공식 예시가 아닙니다.** 이 자료를 돌리는 시험이나 CI는 없고, 적합성 묶음과 `prototype/`의 예시와 상관이 없습니다. 다만 playground의 시험 `goethe-playground/press/test_press.py`의 `test_cells_keep_the_words_of_the_source`가 `goethe-lang/` 아래의 `.goethe`를 모두 읽어 조판의 낱말을 보므로, 이 폴더의 진술도 그 시험이 읽습니다(읽히지 않는 파일은 건너뜁니다). 어휘와 범위 파일의 머리에 `owner: human`이 있지만 사람이 확정한 글이 아니라 실험을 위해 쓴 것입니다(검사기가 `owner:`를 빼거나 `human`으로만 받기 때문입니다). `examples`도 없습니다. 검사기가 바뀌면 결과가 달라질 수 있고, 그때는 이 폴더의 `runs.txt`가 아니라 지금의 실행이 사실입니다. 자료는 모두 합성했습니다.

## 폴더

예제마다 폴더 하나(`01-addition` … `14-fizzbuzz`)이고, 그 안의 하위 폴더 하나가 시도 하나입니다.

| 하위 폴더 | 뜻 |
| --- | --- |
| `a-natural`, `a2-…` | 요구를 지금 문법으로 가장 자연스럽게 쓴 시도 |
| `b0-…`, `b1-…`, `b2-…` | 우회본을 만들다 막힌 중간 판 |
| `b-twisted`, `b-timer` | 우회본 |
| `c-…`, `d-…` | 우회본에 범위 하나만 바꿔 넣은 확인(같은 값, 음수, 정률 쿠폰 따위) |

하위 폴더에는 어휘(`.goethe`, 첫 줄이 `vocabulary`), 범위(`.world`), 기능(`.goethe`, 첫 줄이 `feature`), 구현(`*_service.py`), 결함을 심은 구현(`*_service_buggy*.py`, 그 밖의 `*_service_*.py`)이 있습니다. 결함의 자리에는 `결함:` 주석이 있습니다.

무엇을 바꿨는지는 예제 폴더 `runs`의 설명 줄(`#`)에 있습니다. `runs`는 돌릴 명령의 목록이고(줄마다 `<하위 폴더> <goethe.py의 인자>`), `runs.txt`는 마지막으로 돌린 결과(명령, 종료 코드, 걸린 시간, 출력 원문)입니다. 이 폴더의 `results.tsv`는 실행마다 한 줄, `lines.tsv`는 파일마다 줄 수입니다.

## 다시 돌리기

```bash
cd goethe-lang/research/2026-12-04-simple-features
python3 run.py
```

이름을 주면 그 예제만 돕니다(`python3 run.py 06-counter`). 하위 폴더마다 새 임시 폴더에 `prototype/goethe.py`와 `goethe_lang/`을 복사하고 그 폴더의 파일을 옆에 놓아 돌리므로 저장소의 다른 파일은 건드리지 않습니다. 예제를 모두 돌리면 결과 파일 셋을 다시 씁니다. 걸린 시간은 기기와 부하에 따라 다릅니다. 2026-12-04 클라우드 세션(Python 3.13)에서 모두 도는 데 약 6분(실행 111번, 332.4초) 걸렸고, 그 가운데 오래 걸리는 것은 `05-temperature`(약 3분)와 상태 상한에 걸리는 `questions` 셋(각 30~60초)입니다.

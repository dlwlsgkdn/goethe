# goethe

사람이 읽고 AI가 쓰는 명세 언어 Goethe의 저장소입니다. 여러 모듈로 구성하며, 모듈마다 최상위 폴더를 하나씩 씁니다.

## 모듈

| 모듈 | 내용 | 상태 |
| --- | --- | --- |
| [`goethe-lang/`](goethe-lang/) | 언어의 설계 문서, 사람용과 AI용 안내서, 프로토타입 검사기 | 설계 초안과 프로토타입 |
| [`goethe-playground/`](goethe-playground/) | Goethe의 작성법을 익히고 프로토타이핑을 해 보는 웹 앱. 화면은 책의 조판처럼 짭니다 | 작업실 0 (설계 10절 1단계) |

## 시작하기

언어가 무엇인지는 [`goethe-lang/README.md`](goethe-lang/README.md)에서 시작하시면 됩니다.

프로토타입은 Python만 있으면 실행할 수 있습니다.

```
cd goethe-lang/prototype
sh run_demo.sh
```

## 작업 방식

변경은 평가, 선별, 반영, 확인, 버전으로 이어지는 한 주기로 진행하고 주기마다 버전을 매깁니다. 자세한 내용은 [`CONVENTIONS.md`](CONVENTIONS.md)에 있습니다. 모듈의 버전과 변경 내역은 각 모듈의 `VERSION`과 `CHANGELOG.md`에 있습니다.

## 라이선스

아직 정하지 않았습니다.

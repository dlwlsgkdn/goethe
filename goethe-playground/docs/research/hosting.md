# 저장소 구조와 배포 조사 보고 (조사일 2026-11-22)

표기: 【확인】 = 코드/실행/1차 문서로 확인, 【2차】 = 2차 출처만 있음, 【미확인】 = 확인 못 함, 【추론】 = 확인한 사실에서 끌어낸 것.
실험은 모두 `/private/tmp/claude-501/-Users-dlwlsgkdn-goethe/db4f922f-8dee-487e-a1ce-4ba66d48982c/scratchpad/pg/hosting` (prototype 사본) 안에서 했고, 원본 저장소는 읽기만 했다 (`git status --short` 출력 없음으로 끝에 확인). npm 패키지 설치와 실제 배포는 하지 않았다. 버전 수치는 전부 오늘 `npm view` 와 공식 문서에서 읽은 값이다.

---

## 1. 저장소 구조, 결정 #13~#16, 새 웹 모듈의 자리와 이름 후보

### 1.1 현재 구조 【확인】

```
/Users/dlwlsgkdn/goethe
├── .gitignore        (3줄: __pycache__/, *.pyc, .goethe-evidence.json)
├── README.md         (678 bytes)
└── goethe-lang/
    ├── README.md     (15,234 bytes)
    ├── docs/         decisions.md, design.md, guide-ai.md, guide-human.md, research.md
    └── prototype/    goethe.py(67,084 bytes, 1,602줄) 외 13개 파일
```

- `package.json`, `.github/`, `LICENSE`, 빌드 설정 파일이 저장소에 하나도 없다 (`ls -la .github` → `No such file or directory`, `git ls-files` 21개 전부 위 목록).
- 원격: `origin https://github.com/dlwlsgkdn/goethe.git` (`git remote -v`). 소유자 이름이 git 사용자 이름과 같아 개인 계정 저장소로 보이나, 개인 계정인지 조직인지는 【미확인】 (API 조회 안 함). 이 구분은 2절 Vercel Hobby 조건에서 결정적이다.
- 커밋 5개, 브랜치 main, CI 없음.

### 1.2 최상위 README 가 모듈을 소개하는 방식 【확인】

- `/Users/dlwlsgkdn/goethe/README.md:3` "여러 모듈로 구성하며, 모듈마다 최상위 폴더를 하나씩 씁니다."
- `README.md:7-9` 3열 표 `| 모듈 | 내용 | 상태 |`, 행은 `goethe-lang/` 하나 ("언어의 설계 문서, 사람용과 AI용 안내서, 프로토타입 검사기 | 설계 초안과 프로토타입").
- `README.md:11-20` "시작하기"는 `goethe-lang/README.md` 로 보내고 `cd goethe-lang/prototype; sh run_demo.sh` 를 안내.
- `README.md:22-24` 라이선스 "아직 정하지 않았습니다."
- 새 모듈이 생기면 이 표에 행 하나가 추가되어야 하는 구조다.

### 1.3 결정 #13~#16 (`/Users/dlwlsgkdn/goethe/goethe-lang/docs/decisions.md:51-54`) 【확인】

| # | 내용 | 웹 모듈에 걸리는 제약 |
|---|---|---|
| 13 | 이름 Goethe, 확장자 `.goethe`, 검사기 `goethe.py`. "검색에서는 독일어 학습과 겹치고 PyPI의 `goethe`는 다른 패키지가 쓰고 있어서, 패키지 이름이 필요해지면 `goethe-lang`을 쓴다." | 패키지/사이트 이름에 `goethe` 단독은 피하는 선례. "Goethe 배우기" 류의 이름은 독일어 학습과 더 겹친다 【추론】 |
| 14 | 언어 작업은 `goethe-lang/` 아래에서 한다 (사용자) | 웹 모듈은 `goethe-lang/` 안이 아니라 형제 폴더가 규칙에 맞는다 |
| 15 | 저장소 이름 `goethe`, 멀티 모듈, `goethe-lang` 은 "최상위 폴더 하나를 차지하는 첫 모듈". "저장소는 비공개로 만들었다." 누가: "이름과 구조는 사용자, **비공개는 Claude가 기본값으로 정함**" | 모듈 = 최상위 폴더 1개. 비공개는 사용자의 명시 요구가 아니라 기본값이었다 |
| 16 | 사람이 읽는 글은 존댓말: "README(저장소 최상위와 각 모듈), 사람용 안내서, 검사기의 출력 메시지". "문서에 옮긴 도구 출력은 실제 출력과 글자까지 같게 둔다." | 새 모듈의 README, 레슨 본문, UI 문구는 존댓말 대상. 레슨에 싣는 도구 출력은 실제 출력과 글자 단위로 같아야 한다 |

부수 사실:
- `decisions.md:74-77` 미정 항목: 라이선스, README 영어판. 즉 현재 콘텐츠는 한국어뿐이다.
- `decisions.md:66` 은 존재하지 않는 `docs/README.md` 를 가리킨다 (오래된 경로, 웹 모듈과 무관하지만 문서를 레슨 원천으로 쓸 때 걸린다).
- 레슨 원천이 될 한국어 마크다운: `goethe-lang/docs/guide-human.md` (267줄, 17,671 bytes, 절 12개 + `## 11. 연습 문제` + `## 연습 1의 답`, 코드 펜스 18개), `goethe-lang/README.md` (코드 펜스 12개), `guide-ai.md` (278줄).
- `sh run_demo.sh` 출력은 커밋된 `demo_output.txt` 와 바이트 단위로 같고 결정적이다 (4.4 실험). #16 의 "글자까지 같게"를 기계로 검사할 수 있는 근거.

### 1.4 새 모듈이 들어갈 자리와 이름 후보 (결정 아님)

자리: `/Users/dlwlsgkdn/goethe/<모듈이름>/` 최상위 폴더 (README.md:3, 결정 #14, #15). 이 모듈은 `goethe-lang/prototype/goethe.py` 와 예시 파일에 의존하게 되므로 **저장소의 첫 모듈 간 의존**이 된다.

| 후보 | 근거 | 걸리는 점 |
|---|---|---|
| `goethe-playground/` | 사용자 요청의 "프로토타이핑을 손쉽게"에 직접 대응. TypeScript 문서도 자기 도구를 "Playground"라 부른다 (https://www.typescriptlang.org/_playground-handbook/url-structure.html) | "작성법을 익히는" 학습 기능이 이름에 안 드러남 |
| `goethe-web/` | 학습+놀이터+소개를 다 담을 수 있는 중립 이름. `goethe-lang` 과 같은 `goethe-<명사>` 꼴 | 범위가 넓어 무엇이든 들어갈 수 있음 |
| `goethe-learn/`, `goethe-tour/` | "작성법을 익히는"에 대응 | 결정 #13 이 적은 독일어 학습 검색 충돌이 가장 심해지는 이름 【추론】 |
| `goethe-site/`, `goethe-studio/` | site 는 문서 사이트 성격, studio 는 편집 도구 성격 | 근거가 요청문에 약함 |

npm 이름, `*.vercel.app` 서브도메인 사용 가능 여부는 【미확인】 (비공개 프로젝트 이름을 외부에 조회하지 않았다).

---

## 2. 정적 호스팅 선택지 (비공개 GitHub 저장소 기준)

| 항목 | Vercel (Hobby) | GitHub Pages | Cloudflare Pages (Free) | Netlify (Free, 크레딧제) |
|---|---|---|---|---|
| 비공개 저장소 배포 | **개인 계정 소유 비공개 저장소는 가능**, 조직 소유는 불가 | Free 는 불가. Pro, Team, Enterprise 에서 가능 | GitHub App 에 저장소 접근을 주는 방식. "private" 명시 문구는 【미확인】 | Free 는 "Deploy from AI, Git, or API". "Private organization repos" 는 Pro 에만 표기. 개인 비공개 저장소 명시는 【미확인】 |
| 모노레포 하위 폴더 | Project Settings → Build and Deployment → **Root Directory** | 브랜치 게시는 `/` 또는 `/docs` 만. 그 외는 Actions 워크플로 | 프로젝트별 root directory, 저장소당 Pages 프로젝트 5개까지, Build System V2 이상 | Base directory + Package directory, `netlify.toml` |
| 정적 파일 응답 헤더 | `vercel.json` 의 `headers` | 설정 수단 없음 (서비스 워커 우회) | 출력 폴더의 `_headers` 파일 (규칙 100개, 줄당 2,000자) | 게시 폴더의 `_headers` 또는 `netlify.toml` 의 `[[headers]]` |
| 상업적 사용 | **금지** (개인, 비상업 한정) | 온라인 사업, 전자상거래, 상업 SaaS 용도 금지 | 제한 문구 못 찾음 【미확인】 | Free 에서 상업 프로젝트 허용 |
| 무료 한도 | Fast Data Transfer 100 GB/월, CDN 요청 100만/월, 배포 100회/일, 빌드 45분, 동시 빌드 1 | 사이트 1 GB, 대역폭 100 GB/월(soft), 배포 타임아웃 10분 | 빌드 500회/월, 동시 1, 타임아웃 20분, 파일 20,000개, 파일당 25 MiB, 정적 요청 무료 무제한 | 300 크레딧/월 hard limit. 프로덕션 배포 15크레딧/회, 대역폭 20크레딧/GB, 요청 2크레딧/1만 |
| 한도 초과 시 | 대부분 30일 대기 | soft limit | 빌드 불가 | 모든 프로젝트 일시 중지 ("Site not available") |

### 2.1 Vercel 근거 【확인】

- 비공개 저장소: "You cannot deploy to a Hobby team from a private repository in a GitHub organization, GitLab group, or Bitbucket workspace." / "To deploy commits under a Hobby team, the commit author must be the owner of the Hobby team" / "This only applies to commit authors on GitHub organizations ... It does not apply to collaborators on personal Git accounts." (https://vercel.com/docs/git , "Deploying private Git repositories" 절)
- "Vercel does not support connecting a project on your Hobby team to Git repositories owned by Git organizations." (https://vercel.com/docs/limits)
- 개인 저장소는 Owner 여야 가져올 수 있다: "you must be the repository **Owner**" (https://vercel.com/docs/git/vercel-for-github)
- Root Directory: "By default, your build can access files outside of that directory, and your commands can use `..` to move up a level. If you turn off **Include files outside the root directory in the Build Step** ... your build cannot access files outside of that directory" (https://vercel.com/docs/builds/configure-a-build). `vercel.json` 은 "This file should be created in your project's root directory." (https://vercel.com/docs/project-configuration/vercel-json)
- 빌드 없는 정적 사이트: Framework Preset "Other" + Build Command Override 를 비워 둠 → "This prevents running the build, and your content is served directly." "Other" 는 출력 폴더를 "`public` if it exists or `.`" 로 잡는다 (같은 문서). "Hosting static files such as an index.html file is not classed as a build." (https://vercel.com/docs/limits)
- 헤더: `{"headers":[{"source":"/(.*)","headers":[{"key":"...","value":"..."}]}]}`, "This example configures custom response headers for static files, Vercel functions, and a wildcard that matches all routes." (https://vercel.com/docs/project-configuration/vercel-json). 규칙 수는 rewrite, redirect, header 합쳐 배포당 Routes 2,048개 한도 (https://vercel.com/docs/limits).
- 상업적 사용: "You shall only use the Services under a Hobby plan for your personal or non-commercial use." / "We reserve the right to disable or remove any Project or website deployment on the Hobby plan with or without notice" (https://vercel.com/legal/terms). Fair Use Guidelines 의 "commercial usage" 정의 본문은 마크다운판에서 비어 나와 원문을 읽지 못했다. "financial gain" 정의와 "기부 요청은 예외"는 커뮤니티 글 인용으로만 봤다 【2차】 (https://community.vercel.com/t/donations-on-the-hobby-plan/50665).
- 한도: Hobby 표 "Fast Data Transfer First 100 GB", "CDN Requests First 1,000,000", Projects 200, Deployments per day 100, Build vCPU 2 / 8 GB. "if you exceed your usage limits on the Hobby plan, you will have to wait until 30 days have passed" (https://vercel.com/docs/plans/hobby). Build Time 45분, Concurrent Deployments 1, 저장소당 프로젝트 25개 (https://vercel.com/docs/limits).
- 접근 제한: Hobby 에 "Vercel Authentication for preview and production deployments" 와 Shareable Links 포함 (https://vercel.com/docs/plans/hobby). 사이트 자체를 로그인 뒤로 숨길 수 있다.
- 빌드 Node: "26.x (default), 24.x, 22.x" 만 제공, `package.json` 의 `engines.node` 로 고름 (https://vercel.com/docs/functions/runtimes/node-js/node-js-versions). 빌드는 `git clone --depth=10` (configure-a-build 문서).
- 모노레포 건너뛰기: 변경 없는 프로젝트의 빌드를 자동으로 건너뛰는 기능이 있고 npm/yarn/pnpm/Bun workspaces 가 요건이다. "Changes that are not a part of the workspace definition will be considered global changes and deploy all applications in the repository." (https://vercel.com/docs/monorepos). workspace 가 없는 이 저장소에서 `goethe-lang/` 만 바뀐 커밋이 웹 프로젝트를 다시 배포시키는지는 【미확인】 (배포 실험 안 함).

### 2.2 GitHub Pages 근거 【확인】

- "If the account that owns the repository uses GitHub Free or GitHub Free for organizations, the repository must be public." / "GitHub Pages sites are publicly available on the internet, even if the repository for the site is private (if your plan or organization allows it)." (https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site)
- 요금제 표: Free 는 "GitHub Pages in public repositories", Pro 와 Team 은 비공개 저장소 도구 목록에 "GitHub Pages" (https://docs.github.com/en/get-started/learning-about-github/githubs-plans). Pro/Team 가격은 【미확인】.
- 한도와 금지: 사이트 1 GB, "soft bandwidth limit of 100 GB per month", "soft limit of 10 builds per hour" (Actions 워크플로 게시에는 미적용), 배포 타임아웃 10분, "not intended for or allowed to be used as a free web-hosting service to run your online business" (https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
- 심볼릭 링크: "If your repository contains symbolic links, you will need to publish your site using a GitHub Actions workflow." (https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site). `actions/upload-pages-artifact` 는 tar 에 "not contain any symbolic or hard links" 요구 【2차: 검색 결과의 README 인용】.
- 응답 헤더: 공식 설정 수단이 없고 요청 토론이 열려 있다 (https://github.com/orgs/community/discussions/13309). 우회는 `coi-serviceworker` 【2차】.

### 2.3 Cloudflare Pages 근거 【확인】

- 한도 (https://developers.cloudflare.com/pages/platform/limits/ , dateModified 2026-11-19): 빌드 500회/월, "1 build at a time", "Builds will timeout after 20 minutes", "up to 20,000 files on the Free plan", 파일당 25 MiB, 프로젝트 100개, `_headers` 규칙 100개.
- "On both free and paid plans, requests to static assets are free and unlimited." (https://developers.cloudflare.com/pages/functions/pricing/)
- 모노레포: "You can configure a maximum of 5 Pages projects per repository." / "You must be using Build System V2 or later" (https://developers.cloudflare.com/pages/configuration/monorepos/). 빌드가 root directory 밖 파일을 읽을 수 있는지는 문서에 없음 【미확인】.
- 헤더: `_headers` 는 "in the static asset directory of your project", "Each line in the `_headers` file has a 2,000 character limit." (https://developers.cloudflare.com/pages/configuration/headers/)
- Git 연동: GitHub, GitLab 지원. "All repositories" 또는 "Only select repositories" 선택. Git 연동으로 만든 프로젝트는 "you cannot switch to Direct Upload later" (https://developers.cloudflare.com/pages/configuration/git-integration/).
- Workers 정적 자산이라는 옆길: "requests for static assets on Workers are free", "_headers and _redirects files are supported natively in Workers with static assets" (https://developers.cloudflare.com/workers/static-assets/migration-guides/migrate-from-pages/). Pages 가 유지보수 모드라는 공식 문구는 찾지 못함 【미확인】.

### 2.4 Netlify 근거 【확인】

- 크레딧: Free 300 크레딧/월 "Hard limit". "Production deploys 15 credits each", "Bandwidth 20 credits per GB", "Web requests 2 credits per 10,000 requests". 소진 시 "all of your web projects (sites/apps) are paused and visitors ... will find a `Site not available` page" (https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/how-credits-work/)
  - 【추론: 산술】 트래픽이 0 이어도 프로덕션 배포는 월 300/15 = **20회**가 상한이다. main 에 자주 push 하는 1인 개발과 충돌한다.
- 상업 사용: "On the Free plan, you can deploy commercial projects, personal sites, or other creative explorations." (https://www.netlify.com/blog/introducing-netlify-free-plan/)
- 모노레포: base directory, package directory(UI 에서만 설정), 설정 파일 탐색 순서 package → base → root. "By default, any changes in the base directory (the repository root, by default) trigger a build" (https://docs.netlify.com/build/configure-builds/monorepos/)
- 헤더: `_headers` 를 publish directory 에, 또는 `[[headers]] for = "/*"` (https://docs.netlify.com/manage/routing/headers/)

---

## 3. 빌드 도구 선택지

### 3.1 이 기기의 도구 【확인】

- `node -v` → `v23.1.0`, `npm -v` → `10.9.0`, `python3 --version` → `3.9.6`. pnpm, yarn, bun, deno 없음.
- Node 23 은 EOL 이다: v23 "Oct 16, 2024 ~ May 14, 2025, EOL", 현재 LTS 는 v22, v24, v26. "Production applications should only use Active LTS or Maintenance LTS releases." (https://nodejs.org/en/about/previous-releases)
- 이 Node 에서는 `npm view` 만 실행해도 `ExperimentalWarning: ... Support for loading ES Module in require() is an experimental feature` 가 찍힌다 (실행 출력).
- 현재 버전과 `engines` 를 npm 번들 semver 로 23.1.0 에 대조한 결과:

| 패키지 | 최신 | engines.node | 23.1.0 만족 |
|---|---|---|---|
| vite | 8.3.8 | `^20.19.0 \|\| >=22.12.0` | true |
| astro | 7.4.13 | `>=22.23.4` | true (숫자상) |
| @astrojs/starlight | 0.43.1 | 없음 | - |
| @sveltejs/kit | 3.4.0 | `>=22.17` | true (숫자상) |
| next | 16.4.6 (unpacked 192 MB) | `>=20.9.0` | true |
| typescript | 7.0.2 | `>=16.20.0` | true |
| pyodide | 314.0.8 (unpacked 13.9 MB, 파일 14개) | `>=18.0.0` | true |
| vite-plugin-static-copy | 4.1.1 | `^22.0.0 \|\| >=24.0.0` | **false** |
| vitest | 5.1.1 | `^22.12.0 \|\| ^24.0.0 \|\| >=26.0.0` | **false** |
| @playwright/test | 1.65.1 | `>=20` | true |

  Pyodide 공식 Vite 안내는 `vite-plugin-static-copy` 를 쓴다 (https://pyodide.org/en/stable/usage/working-with-bundlers.html , 단 "tested with Pyodide 0.26.2, Vite 5.4.9"로 오래된 조합). 즉 (나)~(라)를 고르면 로컬 Node 를 22/24/26 LTS 로 바꾸는 일이 먼저다.

### 3.2 메이저 버전 주기 (`npm view <pkg> time`, x.0.0 최초 게시일) 【확인】

- vite: 2.0.0 2021-02 → 3.0.0 2022-07 → 4.0.0 2022-12 → 5.0.0 2023-11 → 6.0.0 2024-11 → 7.0.0 2025-06 → 8.0.0 2026-03
- astro: 1.0.0 2022-08 → 4.0.0 2023-12 → 5.0.0 2024-12 → 6.0.0 2026-03 → 7.0.0 2026-06
- starlight: 아직 0.x. 0.37.0 (2025-11) → 0.43.0 (2026-11), 12개월에 마이너 7개
- next: 12.0.0 2021-10 → 매년 10월 메이저 → 16.0.0 2025-10
- @sveltejs/kit: 1.0.0 2022-12 → 2.0.0 2023-12 → 3.0.0 **2026-10-01** (7주 전)
- pyodide: 0.24.0 2023-09 → 0.29.0 2025-10 → 314.0.0 2026-06 (314.0.0 에서 "Upgraded to Python 3.14.2", "ABI Break Upgraded Emscripten to 5.0.3", https://pyodide.org/en/stable/project/changelog.html)
- 5년 전(2021-11) 기준: Vite 2, Next 12, Astro 와 SvelteKit 은 1.0 이전. Vercel 빌드 Node 는 지금 22/24/26 만 있고 Node 20 은 2026-10-01 폐기 공지가 있다 (Vercel 문서의 changelog 링크 제목). 【추론】 npm 빌드 체인은 어느 것이든 5년 동안 손대지 않으면 호스팅의 Node 폐기에 걸린다.
- 반대쪽 증거: 2023-09 의 Pyodide v0.24.1 이 오늘도 CDN 에서 응답한다. `curl -I https://cdn.jsdelivr.net/pyodide/v0.24.1/full/pyodide.mjs` → 200 (v0.26.4, v0.29.0, v314.0.8 도 200). jsDelivr 는 "permanently cache all files" 라고 적는다 【2차: https://www.jsdelivr.com/github 검색 요약】.

### 3.3 장단점 표

| 기준 | (가) 빌드 없는 단일 HTML + ES 모듈(CDN) | (나) Vite + TS (프레임워크 없음 / Preact / Svelte) | (다) Astro (+Starlight) | (라) SvelteKit | (마) Next.js |
|---|---|---|---|---|---|
| 1인 유지보수 | 의존성 0, 저장소에 package.json 이 없는 현 상태와 연속. 타입 검사와 모듈 분할은 수작업 | devDependency 소수. Vite 메이저가 6~12개월 주기 | Astro + Starlight(0.x) 두 층의 업그레이드 | kit 3.0 이 7주 전 출시 | 연 1회 메이저, 패키지 192 MB, 정적 사이트에 안 쓰는 서버 기능이 대부분 |
| 파이썬 코어 그대로 싣기 | 워커가 `fetch('goethe.py')`. 파일이 서빙 폴더 안에 있어야 함 (복사 또는 링크, 4절) | `import src from '...goethe.py?raw'` 로 문자열 인라인 (https://vite.dev/guide/assets). 루트 밖 경로는 `server.fs.allow` 대상 | 내부가 Vite 라 (나)와 같은 수단 【추론】 | (나)와 같음 【추론】 | `?raw` 는 Vite 기능. Next 에서의 대응 수단은 【미확인】 |
| 한국어 마크다운 레슨 | 변환기가 없음. 브라우저에서 마크다운 라이브러리를 돌리거나 HTML 로 직접 써야 함 | 플러그인이나 직접 변환 필요 | 콘텐츠가 본업. Starlight 는 UI 번역에 Korean 내장, 단일 언어 사이트는 `root` locale + `lang` (https://starlight.astro.build/guides/i18n/). Pagefind 의 한국어 검색 품질은 【미확인】 | mdsvex 등 추가 필요 【미확인】 | MDX 추가 필요 【미확인】 |
| 정적 호스팅 | 그대로 올림. Vercel "Other" 프리셋에서 빌드 생략 | `dist/` 출력, Vercel 에 Vite 프리셋 | "You don't need any extra configuration to deploy a static Astro site to Vercel." (https://docs.astro.build/en/guides/deploy/vercel/) | adapter-static + 루트 레이아웃 `export const prerender = true` (https://svelte.dev/docs/kit/adapter-static) | `output: 'export'` → `out/`. 정적 내보내기에서 Headers, Rewrites, Redirects, Proxy 미지원 (https://nextjs.org/docs/app/guides/static-exports). 헤더는 호스트 설정으로만 |
| 편집기+워커 번들링 | 번들러 없음. CodeMirror 6 은 여러 패키지라 import map 이나 번들해 주는 CDN 이 필요. CDN 중복 인스턴스 문제는 【미확인】 | `new Worker(new URL('./worker.js', import.meta.url), { type: 'module' })` 를 정적 분석해 번들. `new URL()` 이 `new Worker()` 안에 직접 있어야 함 (https://vite.dev/guide/features) | 섬(island) 안에서 Vite 워커 문법 【추론】 | Vite 워커 문법 【추론】 | 자체 번들러, Pyodide 연동 사례 【미확인】 |
| 5년 뒤 빌드 | 빌드가 없어 깨질 것이 CDN URL 뿐 (3.2 의 v0.24.1 응답 참고) | 3.2 의 주기대로 2~3년마다 Node/Vite 업그레이드 필요 【추론】 | Astro 는 19개월에 메이저 3개 | 2.0 → 3.0 이 34개월 | 매년 |

공통 사실:
- Vite 는 TS 를 변환만 하고 타입 검사는 하지 않는다: "Vite only performs transpilation on `.ts` files and does **NOT** perform type checking." (https://vite.dev/guide/features)
- Pyodide 를 CDN 에서 받을 때의 전송 크기 (brotli, 오늘 `curl -I -H "Accept-Encoding: br"` 측정): `pyodide.asm.wasm` 3,439,687 + `python_stdlib.zip` 2,505,155 + `pyodide.asm.mjs` 262,080 + `pyodide.mjs` 7,220 + `pyodide-lock.json` 24,708 = **6,238,850 bytes**. 응답 헤더 `access-control-allow-origin: *`, `cross-origin-resource-policy: cross-origin`, `cache-control: public, max-age=31536000`.
- 【추론: 산술】 Pyodide 를 Vercel 에 직접 올리면 캐시 없는 방문 1회에 약 6.2 MB 라 Hobby 100 GB 는 월 약 16,000회분이다. CDN 에서 받으면 Vercel 대역폭에 잡히지 않는다. Cloudflare Pages 의 파일당 25 MiB 한도는 넘지 않는다 (npm 배포 전체가 13.9 MB).
- 실행 중단에 SharedArrayBuffer 를 쓰려면 헤더가 필요하다: "In order to use interrupts you must be using Pyodide in a webworker", "your server must set appropriate security headers" (https://pyodide.org/en/stable/usage/keyboard-interrupts.html). 이 경우 헤더를 못 거는 GitHub Pages 와 Next 정적 내보내기가 불리하다. 중단을 워커 종료로 처리하면 헤더가 필요 없다 【추론】.
- Pyodide 314.0.x 의 Python 은 3.14 계열이다. goethe.py 는 README 가 3.13 확인(`goethe-lang/README.md:56`), `run_demo.sh:2` 가 "Python 3.9 이상", 이 기기는 3.9.6 이다. **3.14 와 Pyodide 에서 goethe.py 가 도는지는 【미확인】** (이 조사 범위 밖).

---

## 4. goethe.py 를 복사본 없이 웹에 싣는 방법과 CI

### 4.1 goethe.py 가 웹 쪽에 요구하는 것 【확인】

- 의존성은 표준 라이브러리뿐: `goethe.py:14-23` (argparse, copy, hashlib, importlib.util, json, os, random, re, sys, collections).
- 파일 시스템 전제:
  - 어휘 찾기: 기능 파일과 같은 폴더를 `os.listdir` 해서 첫 줄이 `vocabulary <이름>` 인 `.goethe` 를 찾는다 (`goethe.py:580-588`)
  - 범위 파일 기본값: 같은 폴더의 `small.world` (`goethe.py:597`)
  - 증거 장부: 같은 폴더에 `.goethe-evidence.json` 을 쓴다 (`goethe.py:1035-1036`, `1061`)
  - 구현 불러오기: 경로에서 `importlib` 로 모듈을 실행하고 `mod.Service` 를 꺼낸다 (`goethe.py:1134-1140`)
  - 즉 브라우저에서는 편집 중인 파일 전부를 가상 폴더 하나에 써 넣어야 하고, `audit` 는 앞선 명령이 남긴 장부에 의존한다.
- 진입점: `main()` 이 argparse 로 `sys.argv` 를 읽고 종료 코드 0/1/2 를 돌려준다 (`goethe.py:1566-1598`), 파일 끝은 `if __name__ == "__main__": sys.exit(main())` (`:1601-1602`). 출력은 `print` 88곳.
- **원본을 고치지 않고 모듈로 불러 한 프로세스 안에서 돌릴 수 있다** (실험: `import goethe`, `sys.argv` 교체, `contextlib.redirect_stdout`, `goethe.main()`):

```
check place_order.goethe                          code=0  0.15s  결과: 통과. 'checked up to small' 증거를 장부에 기록했습니다.
check place_order_missing_row.goethe              code=1  0.08s
test place_order.goethe --impl order_service.py   code=0  1.08s  'tested 77109 cases'
test ... --impl order_service_buggy.py            code=1  0.15s
questions place_order.goethe                      code=0  0.56s
diff place_order.goethe place_order_v2.goethe     code=1  0.26s
monitor place_order.goethe log_ok.jsonl           code=0  0.00s
audit place_order.goethe                          code=0  0.00s
인자 누락: ('SystemExit', 2)   ← argparse 는 예외로 끝나고 usage 를 stderr 에 쓴다
```
  네이티브 CPython 3.9.6 수치다. Pyodide 에서의 속도는 【미확인】.

### 4.2 싣는 방법과 함정

| 방법 | 동작 | 함정 |
|---|---|---|
| A. 빌드 단계에서 복사 (`cp ../goethe-lang/prototype/goethe.py <출력>/`) | Vercel 은 기본값에서 Root Directory 밖을 `..` 로 읽을 수 있다 (2.1) | ① 복사본을 `.gitignore` 에 넣지 않으면 저장소에 사본이 둘 생긴다 (지금 `.gitignore` 는 3줄뿐). ② "Include files outside the root directory" 를 끄면 깨진다. ③ 로컬 개발 서버를 띄우기 전에도 복사가 돌아야 하고, 원본을 고친 뒤 다시 복사해야 한다. ④ `goethe-lang/` 만 바뀐 커밋이 재배포를 일으키는지는 호스트 설정에 달렸다 (Vercel 건너뛰기, Cloudflare build watch paths, Netlify base directory). 【미확인】 ⑤ 빌드가 0 인 (가)안이 "빌드 명령 한 줄"을 갖게 된다 |
| B. 심볼릭 링크 (`<웹>/public/goethe.py -> ../../goethe-lang/prototype/goethe.py`) | 실험: git 은 mode `120000` 과 경로 문자열 blob 으로 저장한다 (`git ls-files -s`, `git cat-file -p` → `../../goethe-lang/prototype/goethe.py`). `python3 -m http.server` 는 링크를 따라가 67,084 bytes 를 응답했다 | ① `core.symlinks=false` 로 체크아웃하면 링크가 **경로만 든 37바이트 텍스트 파일**이 된다 (실험: `git clone -c core.symlinks=false` 후 `cat` → `../../goethe-lang/prototype/goethe.py`). Windows 기본 환경에서 조용히 깨진다. ② 웹 폴더만 떼어 내면 깨진다 (실험: "깨진 링크: 읽을 수 없음"). ③ GitHub Pages 브랜치 게시는 링크가 있으면 불가, Pages 아티팩트는 링크 금지 (2.2). ④ Vercel, Cloudflare 가 Root Directory 밖을 가리키는 링크를 정적 파일로 풀어 주는지 【미확인】. ⑤ `cp -R` 은 링크를 유지하고 `cp -RL` 만 실체를 복사한다 (실험) |
| C. Vite 의 `?raw` import | "Assets can be imported as strings using the `?raw` suffix." (https://vite.dev/guide/assets). 원본이 JS 번들 안 문자열이 되고 번들 해시로 캐시가 자동 무효화된다 | ① 빌드 도구가 Vite 계열이어야 한다. ② 루트 밖 파일: `server.fs.allow` 기본값은 workspace 루트(없으면 프로젝트 루트)이고 "accessing files outside this directory list that aren't imported from an allowed file will result in a 403" (https://vite.dev/config/server-options). 문서상 import 된 파일은 허용이나 **실험으로는 【미확인】** (Vite 미설치). ③ 문자열을 Pyodide 가상 파일로 다시 써 넣어야 한다. ④ 번들에 67 KB(raw deflate 로 18,123 bytes, 측정)가 더해진다 |
| D. 워커가 런타임에 fetch | 빌드 도구와 무관, (가)안의 기본 수단 | ① 파일이 서빙 트리에 있어야 하므로 결국 A 나 B 가 필요하다. ② 해시 없는 URL 이라 오래된 goethe.py 가 캐시에 남을 수 있다. ③ Vercel 에서 `.py` 가 함수로 잡히는 위치를 피해야 한다: 엔트리포인트 이름은 `app.py`, `index.py`, `server.py`, `main.py`, `wsgi.py`, `asgi.py` 이고 프레임워크 감지는 `requirements.txt`/`pyproject.toml`/`Pipfile` 의 의존성으로 한다 (https://vercel.com/docs/functions/runtimes/python). `goethe.py` 는 해당 없으나 `/api` 폴더는 피해야 한다 |
| E. 저장소 루트를 그대로 서빙 | 복사도 링크도 없이 `../goethe-lang/prototype/goethe.py` 를 fetch | Vercel "Other" 는 `public` 이 없으면 `.` 전체를 서빙하므로 `docs/research.md` 등 **저장소의 모든 파일이 공개**된다 【추론: 문서 문구에서】 |

모든 방법에 공통: goethe.py 를 브라우저로 보내는 순간 **비공개 저장소의 검사기 소스와 예시가 사이트 방문자에게 공개**된다. 라이선스는 미정이다 (`README.md:22-24`, `decisions.md:76`).

### 4.3 CLI 테스트와 웹 스모크 테스트를 한 CI 에서 돌리는 구성 (개요)

확인한 사실:
- `test_goethe.py` 는 15개 테스트이고 로컬에서 5.2초다 (`TMPDIR=... python3 -m unittest test_goethe` → `Ran 15 tests in 5.244s OK`).
- 테스트는 `subprocess.run([sys.executable, "goethe.py", ...])` 로 CLI 를 띄운다 (`test_goethe.py:30-33`). **Pyodide 안에서는 이 방식 그대로 돌릴 수 없다** 【추론: WASM 에 하위 프로세스 없음】. 웹 쪽 검증은 4.1 처럼 `goethe.main()` 을 직접 불러야 한다.
- `sh run_demo.sh` 의 출력은 `demo_output.txt` 와 바이트 단위로 같고 두 번 실행해도 같다 (실험: `diff -q` 일치, 213줄 14,069 bytes, `cmp` 일치). 구분선과 `$ python3 goethe.py ...` 줄은 셸이 찍으므로 (`run_demo.sh:6-14`) 웹과 비교하려면 명령별 블록으로 나눠야 한다.
- `pyodide` npm 패키지는 Node 에서 돈다 (engines `>=18`, core 배포는 "designed mainly for Node", https://pyodide.org/en/stable/usage/downloading-and-deploying.html). 브라우저 없이 같은 런타임으로 스모크 테스트가 가능하다.
- Vercel 은 배포가 끝나면 `repository_dispatch` (`vercel.deployment.success`) 를 보내고 페이로드에 배포 URL 이 있다. 문서 예시가 Playwright 다 (https://vercel.com/docs/git/vercel-for-github).

워크플로 한 개, job 세 개로 나누는 꼴 (개요):
1. `core`: setup-python (3.9, 3.13, 그리고 Pyodide 와 같은 3.14) → `cd goethe-lang/prototype && python -m unittest test_goethe` → `sh run_demo.sh | diff - demo_output.txt`
2. `web-smoke`: setup-node (22/24/26) → 웹 모듈 설치와 빌드 → Node 에서 Pyodide 로 `goethe.py` 원본과 예시를 가상 폴더에 올려 `check` 등을 돌리고 `demo_output.txt` 의 해당 블록과 대조. 싣는 방법이 A 라면 여기서 사본과 원본의 해시가 같은지도 본다
3. (선택) `e2e`: Playwright 1.65.1 로 빌드 결과나 Vercel 미리보기 URL 을 열어 실행 버튼과 출력을 확인

setup-python, setup-node 액션의 현재 메이저 번호는 【미확인】 (`actions/checkout@v6` 은 Vercel 문서 예시에서 봄).

### 4.4 GitHub Actions 무료 한도 (비공개 저장소) 【확인】

- https://docs.github.com/en/billing/concepts/product-billing/github-actions 원문 표 (curl 로 받아 추출): `GitHub Free 500 MB | $12 USD | 10 GB`, `GitHub Pro 1 GB | $18 USD | 10 GB` (아티팩트 저장 | 월 포함 컴퓨트 | 저장소당 캐시).
- "The included compute usage is expressed as a monetary amount, not a fixed number of minutes." 분당 요율: Linux 1-core `$0.002`, Linux 2-core `$0.006`, Windows 2-core `$0.010`, macOS `$0.062`.
- 【산술】 $12 는 Linux 2-core 로 2,000분, 1-core 로 6,000분이다. 예전의 "2,000분" 통념과 같은 양이지만 표기가 금액으로 바뀌었다.
- "The use of standard GitHub-hosted runners is free: In public repositories / For GitHub Pages / For Dependabot". 저장소를 공개로 바꾸면 Actions 가 무료가 된다.
- job 당 6시간, Free 동시 job 20개 (https://docs.github.com/en/actions/reference/limits).
- 【추론】 `core` 는 테스트 자체가 5초라 준비 시간을 합쳐도 1분 안팎이다. 푸시당 전체 3분으로 잡아도 월 660회쯤 돌릴 수 있다 (3분은 가정).

---

## 5. 공유 링크: URL 해시에 압축해 싣기

### 5.1 측정 【확인】

묶는 방식: `{"파일이름": "내용", ...}` 을 `json.dumps(ensure_ascii=False, separators=(",",":"))` 한 UTF-8 → 압축 → base64url (패딩 제거). python3 3.9.6 `zlib` 과 node v23.1.0 의 웹 표준 `CompressionStream` 두 가지로 쟀다.

파일별 원본: `commerce.goethe` 997 bytes (비ASCII 49자), `small.world` 198 (15자), `place_order.goethe` 3,863 (0자), `order_service.py` 3,501 (161자).

| 묶음 | 원본 합계 | JSON 묶음 | raw deflate(9) → base64url | `CompressionStream('deflate-raw')` → base64url | zlib(9) | gzip(9) | lzma | 압축 없이 base64url |
|---|---|---|---|---|---|---|---|---|
| A: commerce + small.world + place_order | 5,058 | 5,230 | 1,673 bytes → **2,231자** | 1,681 → **2,242자** | 2,239자 | 2,255자 | 2,246자 | 6,974자 |
| B: A + order_service.py | 8,559 | 8,976 | 2,773 → **3,698자** | 2,782 → **3,710자** | 3,706자 | 3,722자 | 3,632자 | 11,968자 |
| C: 예시 9개 전부 | 18,204 | 19,304 | 3,287 → 4,383자 | (안 잼) | 4,391자 | 4,407자 | 4,214자 | 25,739자 |
| D: place_order.goethe 하나 | 3,863 | 3,956 | 1,085 → 1,447자 | (안 잼) | 1,455자 | 1,471자 | 1,547자 | 5,275자 |

- 브라우저 표준 API 만으로 된다. node 에서 `deflate-raw`, `deflate`, `gzip` 모두 왕복 복원을 확인했다 (`roundtrip true`). CompressionStream 은 "available across browsers since May 2023", 워커에서도 쓸 수 있다 (https://developer.mozilla.org/en-US/docs/Web/API/CompressionStream).
- 알고리즘 차이는 1% 안팎이다. lzma, bz2 로 바꿔도 이득이 없다.
- 실제 URL 은 여기에 `https://<호스트>/<경로>#` 수십 자가 더 붙는다.
- 추가 시나리오:
  - 바뀐 파일만 싣기 (`place_order.goethe` 를 v2 내용으로 고친 경우, 나머지는 "기본 예시" 참조): 3,827 bytes → **1,451자**
  - 기본 예시 묶음을 deflate 사전(zdict)으로 쓰기: 5,070 bytes → **79자**. 단 CompressionStream 이 사전을 받는지, JS 라이브러리가 지원하는지는 【미확인】
  - 비슷한 기능 파일 3개: 12,793 bytes → 2,352자 (중복이 많아 거의 늘지 않음)
  - 한국어 산문은 덜 줄어든다: `guide-human.md` 17,671 bytes → 8,916자 (원본 바이트의 0.50배)

### 5.2 URL 길이 한계

| 대상 | 한계 | 측정값과의 관계 | 출처 |
|---|---|---|---|
| Chrome/Chromium | 2 MB (`url::kMaxURLChars` = 2,097,152). "Chrome limits URLs to a maximum length of 2MB for practical reasons" | A, B 모두 0.2% 미만 | https://chromium.googlesource.com/chromium/src/+/main/docs/security/url_display_guidelines/url_display_guidelines.md |
| Firefox | `network.standard-url.max-length` 1,048,576 | 여유 | https://bugzilla.mozilla.org/show_bug.cgi?id=1721448 , 【2차】 https://github.com/simonw/research/blob/main/url-limits-investigation/README.md |
| Firefox 방문 기록 | `browser.history.maxUrlLength` 2000 | **A(2,231), B(3,698) 모두 초과.** 기록에 남지 않을 수 있음 | 【2차】 위 simonw 조사 |
| Safari/WebKit | 엔진에 URL 전용 한계 없음(INT32_MAX). Safari UI 층 한계는 2차 자료가 80,000자와 8,000자로 엇갈림 | 【미확인】 | 【2차】 위 조사와 검색 결과 |
| 서버 | 해시는 서버로 가지 않는다: "The fragment is not sent to the server when the URI is requested" | 서버와 CDN 의 URL 한계와 무관 | https://developer.mozilla.org/en-US/docs/Web/URI/Reference/Fragment |
| HTTP 권고 | "RECOMMENDED that all senders and recipients support, at a minimum, URIs with lengths of 8000 octets" | 해시 대신 쿼리스트링에 실으면 이 영역에 들어감 | https://www.rfc-editor.org/rfc/rfc9110.html (4.1절) |
| 옛 통념 2,083자 | IE 의 `INTERNET_MAX_URL_LENGTH`. 2014년 글 | 현행 브라우저의 한계는 아님 | https://learn.microsoft.com/en-us/archive/blogs/ieinternals/url-length-limits |
| Discord | "Message contents (up to 2000 characters)" | **A 도 한 메시지에 안 들어감.** D(1,447)와 "바뀐 파일만"(1,451)은 들어감 | https://docs.discord.com/developers/resources/message |
| Slack | "limit the `text` field to 4,000 characters", 40,000자 초과는 잘림 | A, B 는 4,000 이내, C(4,383)는 초과 | https://docs.slack.dev/reference/methods/chat.postMessage |
| X | 모든 URL 을 t.co 로 감싸 23자로 센다. 원본 URL 길이 상한은 【미확인】 | - | https://docs.x.com/fundamentals/counting-characters |
| iMessage | 사용자 메시지의 링크 한계 공식 문서 없음 | 【미확인】 | - |
| 카카오톡 | 일반 채팅의 글자 수나 URL 한계 자료를 찾지 못함 | 【미확인】 | 검색 결과 없음 |
| QR 코드 | 최대 용량 수치를 문서에서 못 읽음 | 【미확인】 | https://www.qrcode.com/en/about/version.html |

요약: 브라우저 주소창 한계는 문제가 아니다. 문제가 되는 것은 **2,000자 선**이고 (Discord 메시지, Firefox 방문 기록), 가장 작은 3파일 묶음도 이 선을 넘는다.

### 5.3 선례와 대안 비교

| 방식 | 선례 | 서버 필요 | 링크 길이 | 수명 | 비고 |
|---|---|---|---|---|---|
| 해시에 압축 | TypeScript Playground `#code/...` + lz-string `compressToEncodedURIComponent` (https://www.typescriptlang.org/_playground-handbook/url-structure.html). Vue REPL 은 fflate `zlibSync` level 9 + `btoa` (https://raw.githubusercontent.com/vuejs/repl/main/src/utils.ts) | 없음 | 5.1 대로 1.4k~4.4k자 | 링크가 곧 데이터라 사이트가 살아 있는 한 영구. 저장 형식이 바뀌면 옛 링크 호환을 직접 유지해야 함 (Vue REPL 은 헤더 바이트로 옛 형식을 구분) | 내용이 URL 에 그대로 들어가 메신저 서버와 브라우저 기록에 남음 |
| 예시 id 참조 | TypeScript `#example/generic-functions` | 없음 | 수십 자 | 예시 파일이 있는 동안 | 미리 만든 예시와 레슨에만 해당 |
| 서버 저장 + 짧은 id | - | 함수 + 저장소. Hobby 에 Blob 과 Function 100만 회 포함 (https://vercel.com/docs/plans/hobby) | 수십 자 | 저장소 정책에 달림 | 정적 사이트가 아니게 됨. 남용 방지와 삭제 요청 대응이 생김 |
| GitHub gist | Rust Playground 가 공유 코드를 gist 로 올림 【2차: "Code shared from the Rust Playground" gist 다수】 | 익명 gist 생성은 2018-03 에 폐지 (https://github.blog/2018-02-18-deprecation-notice-removing-anonymous-gist-creation/). 사용자 OAuth 나 서버 토큰이 필요 | 수십 자 | GitHub 에 달림 | 사용자에게 GitHub 로그인을 요구하거나 서버 토큰을 관리해야 함 |

---

## 6. 함의: 가장 손이 덜 가는 배포 구성과 그 한계

조사한 사실이 가리키는 "손이 가장 덜 가는" 조합 (설계 결정 아님):

1. **호스트는 Vercel Hobby + GitHub 연동, Root Directory = 새 모듈 폴더.** 비공개 저장소를 무료로 연동 배포할 수 있다고 문서가 명시한 곳은 Vercel (개인 계정 소유일 때)뿐이다. GitHub Pages 는 Free 에서 비공개 저장소 불가, Netlify 는 프로덕션 배포 월 20회 상한, Cloudflare 는 한도는 가장 넉넉하나 비공개 저장소 명시와 루트 밖 파일 접근이 【미확인】.
2. **goethe.py 는 빌드 단계 복사(A) 또는 `?raw`(C).** Vercel 은 기본값에서 `..` 접근을 허용한다. 심볼릭 링크는 Windows 체크아웃과 호스트별 처리에서 조용히 깨지는 것을 실험으로 봤다.
3. **Pyodide 는 jsDelivr CDN 에서.** 첫 방문 약 6.2 MB 가 Vercel 대역폭에서 빠지고, CORS/CORP 헤더가 이미 붙어 있으며, 3년 전 버전도 응답한다.
4. **공유 링크는 해시 + `CompressionStream('deflate-raw')` + base64url.** 서버도 의존성도 없다.
5. **CI 는 GitHub Actions 한 워크플로**, Free 의 $12(2,000분 상당)로 충분하다.

이 구성의 한계:

- **Hobby 는 개인, 비상업 한정이고 Vercel 이 통지 없이 내릴 수 있다** (약관). Goethe 가 수익과 연결되거나 저장소가 조직 소유로 옮겨지면 Pro 가 필요하다 (Pro 개발자 좌석 $20/월, Hobby 문서). 소유자가 개인 계정인지부터 【미확인】.
- **비공개 저장소인데 사이트는 공개가 된다.** 검사기 소스, 예시, 레슨이 방문자에게 나가고 라이선스는 미정이다. 숨기려면 Vercel Authentication 을 켜야 하는데 그러면 "공유"가 성립하지 않는다. 한편 비공개는 사용자 요구가 아니라 기본값이었고 (결정 #15), 공개로 바꾸면 GitHub Pages 와 Actions 무료가 열린다.
- **런타임 차이가 검증되지 않았다.** Pyodide 314 는 Python 3.14 인데 goethe.py 는 3.13 과 3.9.6 에서만 돌려 봤다. 기존 회귀 테스트는 subprocess 방식이라 Pyodide 에서 그대로 못 돈다. `demo_output.txt` 가 결정적이라는 점은 골든 파일 대조의 발판이 된다.
- **공유 링크는 최소 묶음도 2,000자를 넘는다** (A 2,231자, B 3,698자). Discord 한 메시지와 Firefox 방문 기록에 걸리고 카카오톡은 【미확인】. "바뀐 파일만"(1,451자)이나 사전 방식(79자)으로 줄일 수 있으나 형식이 복잡해지고 옛 링크 호환 부담이 생긴다.
- **빌드 도구를 얹는 순간 Node 수명 주기에 묶인다.** 이 기기의 Node 23.1.0 은 EOL 이고 일부 도구의 engines 에서 벗어난다. Vercel 은 22/24/26 만 제공한다. 빌드 없는 (가)는 이 문제가 없지만 한국어 마크다운 레슨 변환과 편집기 모듈 묶기를 손으로 해야 하고, goethe.py 복사 때문에 어차피 빌드 명령 한 줄은 생긴다.
- **CDN 의존.** jsDelivr 가 막힌 망이나 오프라인에서는 실행부가 뜨지 않는다. 직접 호스팅으로 바꾸면 Hobby 100 GB 가 월 약 16,000회 첫 방문분이 된다.
- **확인하지 못한 것:** 실제 Vercel 배포 동작 (`goethe-lang/` 만 바뀐 커밋의 재배포 여부 포함), Vite `?raw` 의 루트 밖 import, Vercel/Cloudflare 의 심볼릭 링크 처리, Safari 와 카카오톡의 URL 한계, Fair Use 의 상업적 사용 정의 원문, GitHub Pro 가격, Pagefind 한국어 검색 품질.
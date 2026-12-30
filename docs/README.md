# ai-career

충청남도교육청 인공지능직업교육센터 진로탐색 온라인 서비스(AI진로탐색 온라인서비스, 26-010) 사용자 화면 퍼블리싱 저장소입니다.

- 디자인: Figma 「26_010 인공지능직업체험 WRDS」
- 화면 목록·진행 현황: 업무진행현황표(구글시트, 「업무진행현황표」 탭) · 폴더 설명: 같은 시트 「디렉토리구조」 탭
- 작업: UIUX디자인부

> 공개 저장소입니다. 발주처 문서(제안요청서·화면설계서 원본·업무진행현황표), 사내 서버 주소, 계정·비밀번호·API 키, 발주처 제공 원본 리소스는 올리지 않습니다.

---

## 한눈에 보기

이 저장소는 **두 덩어리**로 나뉘고, 둘 다 26-003 특수교육원(nise.go.kr/sedata) 개발 서버와 경로가 똑같습니다. 테마 이름만 이 사업 이름(`krds-career`, 26-003은 `krds-sedis`)입니다.

| 폴더 | 무엇 | 서버로 가는 방식 | 작성 |
|---|---|---|---|
| `vendor/krds/` | KRDS 공식 원본 | **폴더째 그대로 복사** | 외부(수정 금지) |
| `public-ui/themes/krds-career/pub/` | 퍼블리싱 CSS · JS · 이미지 · **HTML** | **폴더째 그대로 복사** | UIUX디자인부 |
| `tools/styleguide/` | 스타일가이드 · 아이콘 CSS를 만드는 스크립트 | 올리지 않음 | UIUX디자인부 |

퍼블리싱 HTML은 26-003 작업 서버처럼 `pub/kr/html/` 안에 둡니다(26-003: `pub/kr/html/guide/…`). 서버에도 같은 자리에 올라가고, 개발팀은 이 HTML을 보고 CMS 템플릿 · 콘텐츠로 옮깁니다.

## 폴더 구조

```
ai-career/
├─ vendor/krds/                            ① KRDS 공식 원본 (krds-uiux 1.1.0) — 수정 금지
│  ├─ css/ token · component · common · plugin
│  ├─ js/  component · plugin
│  ├─ fonts/
│  └─ img/component/ icon · favicon
│
├─ public-ui/themes/krds-career/pub/       ② 퍼블리싱 결과물
│  ├─ _common/resources/                   사이트 공통
│  │  ├─ css/ krds-base.css · krds-custom.css
│  │  ├─ js/  krds-base.js · krds-display.js · krds-custom.js
│  │  ├─ font/                             프로젝트 별도 사용 글꼴
│  │  └─ img/ common · ico(krds · ph) · logo · sns
│  └─ kr/                                  프로젝트 전용
│     ├─ css/                              icon.css(아이콘 .svg-icon.ico-*) · common.css(공통 컴포넌트) · main.css · 화면별 css …
│     ├─ js/                               common.js(모든 화면 공통 동작) · main.js …
│     ├─ img/ common · type(흥미 유형 배지) · job(직업 캐릭터) · main …
│     ├─ video/
│     ├─ tmpl/                             공통 조각 (확인용)
│     │  ├─ header.html                    공통 머리(헤더 · 1차 · 2차 메뉴)    → 서버 chrome.html
│     │  ├─ footer.html                    공통 푸터                           → 서버 chrome.html
│     │  ├─ include.js                     머리 · 푸터를 화면에 붙이는 확인용 스크립트
│     │  └─ cm-page-top.html               페이지 타이틀 공통 마크업 견본
│     └─ html/                             퍼블리싱 HTML
│        ├─ index.html                     메인 화면
│        ├─ sub-layout.html                서브레이아웃 — 새 서브 화면은 복사해서 시작
│        ├─ styleguide/styleguide.html     프로젝트 스타일가이드 (Figma 01~20 구현 · 확인용 · 서버에 올리지 않음)
│        ├─ sub01/                         1차 메뉴: 진로 진단
│        ├─ sub02/                         1차 메뉴: 직업 알아보기
│        ├─ sub03/                         1차 메뉴: 진학 정보
│        ├─ sub04/                         1차 메뉴: 참여·소식 (공지사항 = 게시판 기준 화면)
│        ├─ sub05/                         1차 메뉴: 센터 소개
│        ├─ event/                         이벤트 페이지 (MBTI · 타로, 메뉴 밖 · 별도 스타일)
│        └─ sitemap/                       메뉴 밖 화면 (사이트맵 · 개인정보처리방침 등 푸터 링크)
│
├─ tools/styleguide/                       ③ 스타일가이드 · 아이콘 CSS 생성 스크립트 (서버에 올리지 않음)
│  ├─ gen_sg.py · styleguide_base.css      styleguide.html · styleguide.css 생성
│  ├─ gen_icon.py                          kr/css/icon.css 생성
│  └─ data/                                색 묶음 · 아이콘 순서 · 구역 설명 등 생성용 자료
│
└─ docs/                                   문서 (md 파일은 모두 여기)
   ├─ README.md                            이 문서 — 폴더 구조 · 규칙 · 작업 기록
   └─ UI-PROJECT.md                        프로젝트 특이사항 · 원본 수정 기록
```

### 이 저장소에 두지 않는 것 (CMS · 개발팀 몫)

서버에는 있지만 퍼블리싱에는 필요 없는 파일입니다. 개발팀이 퍼블리싱 결과를 보고 만들거나 누리지음 CMS가 이미 가지고 있습니다.

| 파일 | 하는 일 | 퍼블리싱에서는 |
|---|---|---|
| `public-ui/themes/krds-career/theme.css` · `theme.js` | CMS 마크업 · 데이터를 퍼블리싱 모양에 맞추는 보정 | 만들지 않음 |
| `home-stats.js` | 메인 통계 숫자를 실제 데이터로 채움 | 숫자는 고정값으로 넣음 |
| `public-ui/menu-popup.js` | 전체메뉴를 CMS 메뉴 데이터로 그림 | 메뉴는 고정 마크업 |
| `public-ui/page-feedback.js` | 만족도 조사 | 모양이 필요하면 마크업만 |
| `public-ui/board-skin.*` · `cms-public.css` | CMS 게시판 · 공통 화면 기본 스타일 | 게시판 모양은 개발팀과 맞춤 |
| `templates/` (`chrome.html`, `preview.html`, `board-*.html` …) | 서버가 HTML을 조립하는 틀 | `pub/kr/html/`을 보고 개발팀이 옮김 |
| 기능 앱(26-003의 `sedis/assets/` 같은 폴더), `vendor/echarts` 등 | 통계 · 차트 등 기능 동작 | 만들지 않음 |

---

## 퍼블리싱 HTML이 서버로 가는 길

서버(누리지음 CMS)는 화면마다 HTML 파일을 두지 않습니다. **화면 종류별 틀 몇 개 + 공통 조각 하나**에 데이터를 채워 화면을 만듭니다.

| 우리가 만드는 것 (`pub/kr/html/`) | 서버에서 들어가는 곳 (CMS 템플릿) |
|---|---|
| `kr/tmpl/header.html` · `kr/tmpl/footer.html` | `fragments/chrome.html` (모든 화면 공통) |
| 메인 화면 | `pages/preview.html` (메인) |
| 서브 화면의 `content:start` ~ `content:end` 사이 (페이지 타이틀 포함) | `pages/preview.html` 본문 자리 — CMS 콘텐츠 또는 기능 화면 |
| 공지사항 목록 · 상세 (`sub04_01`, `sub04_01_view`) | `pages/board-list.html` · `board-post.html` |

그래서 퍼블리싱 HTML은 **개발팀이 나누기 쉽게** 아래 규칙으로 만듭니다.

## 작성 규칙

1. **새 서브 화면은 서브레이아웃(`sub-layout.html`)을 복사해서 시작합니다.** CSS · JS 불러오는 순서와 페이지 타이틀 · 본문 자리가 이미 들어 있습니다.
2. **머리 · 푸터는 `kr/tmpl/` 파일 하나만 고칩니다.** 화면마다 복사하지 않습니다.
3. **본문은 `<!-- content:start -->` ~ `<!-- content:end -->` 사이에만 씁니다.**
4. **데이터로 채울 자리는 주석으로 표시합니다.** 예) `<!-- data: 공지사항 최근 3건 -->`
5. **경로는 루트 절대경로로 씁니다.** `/vendor/…`, `/public-ui/…` — 개발팀은 `@{/…}`로 감싸기만 하면 됩니다.
6. **스타일 · 스크립트는 파일에만 씁니다.** 화면 안 `<style>` · 인라인 `style=""` · `<script>` 코드는 쓰지 않습니다.
7. **게시판은 공지사항 목록 · 상세(`sub04/sub04_01`, `sub04_01_view`) 한 쌍을 기준으로 만듭니다.** 26-003 게시판 마크업을 유지하고, 다른 게시판도 같은 틀을 씁니다.
8. **화면 ID를 맨 위 주석에 적습니다.** 화면 이름 · 서버 틀(preview / board)도 같이 적습니다.
9. **페이지 타이틀은 공통 마크업 하나(`kr/tmpl/cm-page-top.html`)로 씁니다.** 모든 서브 화면이 이 마크업을 복사해 `content:start` 바로 아래에 두고 문구 · 경로만 바꿉니다(개발팀은 템플릿 조각으로 만들어 CMS 메뉴 데이터로 채움). 클래스 이름 · 요소 순서는 화면마다 바꾸지 않고, 타입은 `.cm-page-top`에 수정자 클래스(`--basic` · `--emphasis` · `--h360` · `--title-hidden`)만 덧붙여 구분합니다. 모양은 `kr/css/common.css`에서 처리하고, 메뉴별 배경 이미지는 `style="--page-top-img:url(…)"` 변수 하나로 넘깁니다. 메인(index.html)에는 페이지 타이틀을 두지 않습니다.
10. **`href="#"`는 쓰지 않습니다.** 갈 곳이 아직 없는 링크는 `href="javascript:void(0);"`로 두어 눌러도 아무 반응이 없게 하고, 주소가 정해지면 실제 경로로 바꿉니다. 페이지를 옮기지 않고 동작만 하는 것(열기 · 닫기 · 탭 등)은 `<a>` 대신 `<button type="button">`을 씁니다.

### 파일 이름 — 메뉴 뎁스 구조

화면 HTML은 **1차 메뉴 폴더(`sub01`~`sub05`) 안에 메뉴 번호로** 짓습니다. 번호는 실제 메뉴 순서(사이트맵)를 따르고, 화면 ID(업무진행현황표)는 파일 맨 위 주석에 적습니다.

- 2차 메뉴가 화면 하나면 `sub01_04.html`, 3차까지 있으면 `sub01_01_01.html`
- 게시판 상세 · 하위 화면은 뒤에 붙임: `sub04_01_view.html`, 같은 화면의 상태는 `sub03_01_01_list.html`처럼
- 경로는 모두 `pub/kr/html/` 아래 — 예) `pub/kr/html/sub01/sub01_01_01.html`
- 메뉴 밖 화면: 이벤트 `event/mbti_01.html`, 푸터 링크 `sitemap/privacy.html`
- CSS · JS: 영문 소문자와 하이픈만. 프로젝트 전용 파일은 메뉴 번호나 화면 이름으로 — 예) `kr/css/sub03.css`, `kr/css/event-tarot.css`

| 폴더 · 파일 | 메뉴 | 화면 ID |
|---|---|---|
| **sub01/** | **진로 진단** | |
| sub01_01_01 · _02 · _03 | 학생 진단 — 기본 정보 입력 · 직업흥미 진단 · 결과지 | U-01-01-01 · 02 · 03 |
| sub01_02_01 · _02 · _03 | 학부모 진단 — 기본 정보 입력 · 자녀 관찰 진단 · 결과지 | U-01-02-01 · 01Q · 02 |
| sub01_03_01 · _02 | 홍보관 체험 결과 — 결과 연계 · 결과지 | U-01-03-01 · 02 |
| sub01_04 | 진단 이용 안내 | U-01-04-01 |
| **sub02/** | **직업 알아보기** | |
| sub02_01_01 · _02 | 직업 소개 — 직업 목록 · 직업 상세 | U-02-01-01 · 02 |
| sub02_02 | 흥미 유형별 직업 | U-02-02-01 |
| sub02_03 | 이달의 직업 | U-02-04-01 |
| **sub03/** | **진학 정보** | |
| sub03_01_01 (+ `_list`) | 직업계고 찾기 — 학교 목록 (충남 지도 / 지역 학교 목록 상태) | U-03-01-01 |
| sub03_01_02 | 직업계고 찾기 — 학교 비교 (학교 변경 창 포함) | U-03-01-05 |
| sub03_01_view_01 ~ _06 | 학교 상세 — 학교 소개 · 학과·교육과정 · 입학 정보 · 홍보영상 · 시설 탐방 · 위치·통학 | U-COM-01-T01 ~ T06 |
| sub03_02_01 · _02 | 관심 학과 찾기 — 학과 목록 · 학과 상세 | U-03-02-01 · 02 |
| sub03_03_01 · _02 | 지도로 학교 찾기 — 학교 지도 · 통학 정보 | U-03-03-01 · 02 |
| sub03_04_01 · _02 | 미리 가보는 학교 — 홍보영상 목록 · 시설 탐방 목록 | U-03-05-01 · 02 |
| **sub04/** | **참여·소식** | |
| sub04_01 · sub04_01_view | 공지사항 — 목록 · 상세 (**게시판 기준 화면**, 26-003 게시판 마크업 유지) | U-04-03-01 · 02 |
| sub04_02 | 자주 묻는 질문 | U-04-04-01 |
| **sub05/** | **센터 소개** | |
| sub05_01 | 기관 소개 | U-04-05-01 |
| sub05_02 | 홍보관 체험 안내 | U-04-05-02 |
| **event/** | **이벤트 (메뉴 밖)** | |
| mbti_01 · _02 · _03 | MBTI 직업 탐색 — 인트로 · 문항 · 결과 | U-04-01-01 · 01Q · 02 |
| tarot_01 · _02 | 진로 행운 타로 — 카드 선택 · 결과 | U-04-02-01 · 02 |
| **sitemap/** | **메뉴 밖** | |
| privacy | 개인정보처리방침 | U-90-03 |

- 화면 ID와 메뉴 번호가 다른 곳(이달의 직업 U-02-04 → `sub02_03`, 미리 가보는 학교 U-03-05 → `sub03_04`, 센터 소개 U-04-05 → `sub05`)은 메뉴 순서를 따랐습니다.
- AI 진로 도우미(U-90-01)는 학생 진단 화면 안의 플로팅 요소라 별도 파일 없이 해당 화면에 넣습니다. 모달(영상 · 사진 보기, 결과 QR)은 스타일가이드 모달로 처리해 파일을 만들지 않습니다.

### CSS · JS 불러오는 순서

| 순서 | 파일 | 위치 |
|---|---|---|
| 1 | `/vendor/krds/css/plugin/swiper-bundle.min.css` (슬라이드 쓸 때만) | head |
| 2 | `/vendor/krds/css/component/output.css` | head |
| 3 | `…/pub/_common/resources/css/krds-base.css` | head |
| – | (서버) `theme.css` — 개발팀 | head |
| 4 | `…/pub/_common/resources/css/krds-custom.css` | head |
| 4-1 | `…/pub/kr/css/icon.css` (아이콘 `.svg-icon.ico-*`) | head |
| 5 | `…/pub/kr/css/common.css` (프로젝트 공통 컴포넌트) | head |
| 5-1 | `…/pub/kr/css/(화면 전용).css` | head |
| 6 | `…/pub/_common/resources/js/krds-display.js` | head |
| 7 | `/vendor/krds/js/plugin/swiper-bundle.min.js` (슬라이드 쓸 때만) | body 끝 |
| 8 | `/vendor/krds/js/component/ui-script.js` | body 끝 |
| 9 | `…/pub/_common/resources/js/krds-custom.js` | body 끝 |
| 10 | `…/pub/_common/resources/js/krds-base.js` | body 끝 |
| – | (서버) `theme.js` · `menu-popup.js` — 개발팀 | body 끝 |
| 11 | `…/pub/kr/js/common.js` (프로젝트 공통 — 이벤트 바로가기 롤링 등) | body 끝 |
| 11-1 | `…/pub/kr/js/(화면 전용).js` | body 끝 |

`…`는 `/public-ui/themes/krds-career`입니다. 26-003 실서버와 같은 순서입니다.

### 어디에 쓸지 판단하는 순서

1. 이미 있는 공통 스타일 · 컴포넌트로 되는지 먼저 확인 → `_common/resources/css/krds-custom.css`
2. KRDS 모양을 바꿔야 하면 `vendor/krds/`는 두고 `krds-custom.css`에서 덮어쓰기
3. 모든 화면 공통 마크업(머리 · 푸터 · 설정 창) → `pub/kr/tmpl/`
4. 프로젝트 전용 스타일 · 동작 → `kr/css/`, `kr/js/`
5. 이벤트 페이지는 사이트 스타일과 섞지 않고 `kr/css/event-*.css`
6. `vendor/krds/`나 `krds-base.*`를 꼭 고쳐야 하면 멈추고 확인한 뒤, 고친 내용을 `docs/UI-PROJECT.md`에 기록

---

## 로컬에서 확인하기

저장소 폴더 **맨 위**에서 간단한 서버를 띄웁니다. 맨 위에서 띄워야 `/vendor/…`, `/public-ui/…` 경로가 서버와 같아집니다.

```bash
python3 -m http.server 8000
```

브라우저에서 `http://127.0.0.1:8000/public-ui/themes/krds-career/pub/kr/html/` (메인)을 엽니다. 파일을 더블클릭해서 열면 머리 · 푸터가 붙지 않습니다.

---

## 브랜치

| 브랜치 | 용도 |
|---|---|
| `main` | 확인을 마친 결과물. 개발팀 전달 기준 |
| `design/이름` | 각자 작업 브랜치. 예) `design/jseonae` |

작업 브랜치에서 작업하고, 확인이 끝나면 `main`으로 합칩니다(PR).

> 지금은 초기 세팅 중이라 `main`에서 바로 작업합니다. 초기 세팅이 끝나면 각자 `design/이름` 브랜치를 만들어 위 방식으로 진행합니다.

---

## 작업 기록

PR을 올리거나 `main`에 합칠 때마다 아래에 한 줄씩 남깁니다. 작업 폴더별로 무엇이 바뀌었는지 적습니다.

| 날짜 | 작업자 | 화면·폴더 | 변경 내용 |
|---|---|---|---|
| 2026-12-30 | UIUX디자인부 | 전체 | 저장소 초기 세팅 — 26-003 특수교육원 개발 서버 구조(`vendor/krds/`, `public-ui/themes/krds-career/pub/`, 퍼블리싱 HTML `pub/kr/html/`), KRDS 원본(krds-uiux 1.1.0), KRDS 기본 보정 파일(26-003), 서브레이아웃 · 공통 조각, 문서(`docs/`) |
| 2026-12-30 | UIUX디자인부 | `pub/kr/` | 공통 조각 폴더 `html/_inc/` → `kr/tmpl/`로 이름 변경 · html 밖으로 이동 (디자인팀 원본 퍼블리싱의 `kr/tmpl/`과 같은 위치) |
| 2026-12-30 | UIUX디자인부 | `_common/resources/font/` | Pretendard 1.3.9 웹폰트(woff2 subset 9개 굵기) + OFL 라이선스 추가 |
| 2026-12-30 | UIUX디자인부 | `_common/resources/font/` · `krds-base.css` | Pretendard GOV 선언을 Pretendard로 교체, 스타일가이드 굵기 3개(400·700·800)만 남기고 나머지 6개 파일 삭제 |
| 2026-12-30 | UIUX디자인부 | `_common/resources/img/ico/` | 화면에서 쓴 아이콘 추가 — KRDS 시스템 12개(Figma 추출), Phosphor 54개 모양(선 54 + 채움 43 = 97개, 공식 패키지 2.1.1, MIT) |
| 2026-12-30 | UIUX디자인부 | `_common/resources/img/ico/ph/` | Figma 세트에 없는 채움 아이콘 11개 삭제(check · minus · arrow 계열 · link 계열 · arrows-clockwise · arrow-counter-clockwise의 `_fill`) |
| 2026-12-30 | UIUX디자인부 | `_common/resources/img/ico/ph/` | Phosphor 97개를 디자인 파일(WRDS) 세트에서 다시 받아 교체(공식 패키지 → 디자인 파일 기준) |
| 2026-12-30 | UIUX디자인부 | `_common/resources/css/krds-custom.css` | Figma 프로젝트 스타일가이드와 KRDS 1.1.0 차이 정리 — 색(navygray · 브랜드 · 차트 · 흥미 유형), 역할 색, 글자, 간격(10px · 28px), 그림자, 버튼 · 입력 · 셀렉트 · 칩 · 태그 · 배지 |
| 2026-12-30 | UIUX디자인부 | `_common/resources/css/krds-custom.css` | KRDS에 없는 변형 추가 — 버튼 색 클래스(navy · white · gray · danger · warning · success), 네모 테두리 아이콘 버튼(`.krds-btn.icon.border`), 체크박스 small |
| 2026-12-30 | UIUX디자인부 | `kr/css/common.css` · `kr/tmpl/*` · `kr/img/{common,type,job}` · `kr/html/guide/` | 프로젝트 공통 컴포넌트 작성 — 헤더 · 푸터 · 페이지 타이틀(강조형 · 360 · 기본형) · 흥미 유형 배지 · 직업 캐릭터 · 유형 칩 · 유형 탭 · 동그란 탭 · 밑줄 탭, 모아 보기 페이지 |
| 2026-12-30 | UIUX디자인부 | `kr/html/styleguide/styleguide.html` · `kr/css/styleguide.css` · `_common/resources/img/ico/krds/` · `kr/img/job/hero.png` · `krds-custom.css` | 스타일가이드 페이지 — `guide/components.html`을 `styleguide/styleguide.html`로 바꾸고 Figma 「프로젝트 스타일가이드」 20개 구역(컬러~배지)을 같은 순서 · 문구로 구현. 견본은 실제 CSS로 그리고 마우스 올림 · 누름은 견본 전용 클래스로 고정. KRDS 아이콘 157개 SVG 추가. krds-custom : 체크박스 일부 선택(indeterminate) 추가, 체크박스 small 선택 표시 오류 수정 |
| 2026-12-30 | UIUX디자인부 | `kr/html/styleguide/styleguide.html` · `kr/css/styleguide.css` | 스타일가이드를 탭으로 묶음(전체 · 기초 · 아이콘 · 입력·선택 · 컴포넌트 · 레이아웃 · 프로젝트 에셋 — 아이콘은 같은 날 따로 뺌 — 아이콘 탭의 구역 목록은 시스템 아이콘(KRDS) · Phosphor 두 묶음으로 이동). 탭바는 위에 붙고 탭 아래 구역 목록으로 이동, 주소 끝(#form 등)에 탭 기억. 20개 구역 폭을 모두 같게(화면 폭 · 내용 1440, 1920 견본만 끝까지) 맞춤 |
| 2026-12-30 | UIUX디자인부 | `krds-custom.css` · `kr/css/styleguide.css` | 버튼 tertiary navy를 Figma 변경안으로 수정(기본 흰 바탕 · 올림 navygray-10 · 누름 navygray-20 · 비활성 테두리 없음, 변수 button-navy-line-fill-hover/pressed 추가). 스타일가이드 구역 목록에 선택 상태(지금 보는 구역) 추가 |
| 2026-12-30 | UIUX디자인부 | `kr/tmpl/*` · `kr/html/sub-layout.html` · `kr/html/styleguide/styleguide.html` · `docs/README.md` | `href="#"`를 모두 `href="javascript:void(0);"`로 바꿈(눌러도 위로 튀지 않게), 작업 규칙 10번 추가 |
| 2026-12-30 | UIUX디자인부 | `kr/css/icon.css` · `_common/resources/img/ico/krds/` · `kr/css/common.css` · `kr/html/{index,sub-layout}.html` · 스타일가이드 | 아이콘 부품 만듦 — KRDS와 같은 `<i class="svg-icon ico-이름">`(KRDS 157 · Phosphor 103), 불러오는 순서 4-1에 icon.css 추가, common.css의 ico-copy는 icon.css로 옮김. 스타일가이드 : 아이콘을 누르면 코드 복사, 입력 · 선택 탭 컴포넌트마다 「코드 보기 · 코드 복사」 추가(코드 보기 막대는 파란 글자 · 옅은 파란 바탕 · 펼침 화살표로 눈에 띄게) |
| 2026-12-30 | UIUX디자인부 | `kr/html/styleguide/styleguide.html` | 컴포넌트 탭(버튼 · 아이콘 버튼 · 텍스트 버튼 · 태그 · 배지 outline · solid · solid-pastel · 비활성 · 점 · 숫자)에 「코드 보기 · 코드 복사」 추가 |
| 2026-12-30 | UIUX디자인부 | `kr/html/styleguide/styleguide.html` | 탭바 구역의 학교 상세 / 탭 · 학교 보기 / 본문 탭 상태 견본을 좌우로 나란히(기본 → 선택 순서) |
| 2026-12-30 | UIUX디자인부 | `kr/css/common.css` · `kr/html/styleguide/styleguide.html` | 레이아웃에서 프로젝트 에셋으로 4가지를 빼냄 — 단계 표시(.cm-page-step, 어두운 바탕 .cm-page-step--inverse 추가) · 안내 링크 상자(.cm-guide-link 새 부품, 흰 바탕용 --line) · 로고(.cm-logo, 어두운 바탕 .cm-logo--inverse 추가) · 그림(페이지 타이틀 그림 · 히어로 캐릭터). 스타일가이드 에셋 탭에 21~24 구역으로 추가(Figma 01~20 밖) |
| 2026-12-30 | UIUX디자인부 | `kr/html/styleguide/styleguide.html` | 스타일가이드 안의 모든 링크 경로를 `javascript:void(0);`로(로고 코드 포함, 붙여 넣은 헤더 · 푸터 링크도 이 화면에서만 바꿈). 그대로 둔 것 : 건너뛰기 링크(#container) · 구역 목록 링크(#sg-…) |
| 2026-12-30 | UIUX디자인부 | `kr/css/common.css` · `kr/js/common.js`(새 파일) · `kr/tmpl/header.html` · `kr/html/{index,sub-layout}.html` · 스타일가이드 | Figma 「스타일가이드_21 프로젝트 에셋」 반영 — 로고(컬러 · 흰색), 이벤트 버튼 롤링(2.5초마다 위로 0.4초 · 마우스 올림/키보드 초점 때 멈추고 두 버튼 나란히 펼침 · 글자 그러데이션). 스타일가이드 에셋 탭 21을 Figma 구역으로 바꾸고, 따로 만들었던 로고 구역은 합침(22 단계 표시 · 23 안내 링크 상자 · 24 그림으로 번호 정리) |
| 2026-12-30 | UIUX디자인부 | `kr/css/common.css` · `kr/js/common.js` · `kr/img/common/diag-banner.png` · 스타일가이드 | Figma 21 프로젝트 에셋에 새로 생긴 6가지 반영 — 직업 목록 항목(.cm-job-item, 펼치기 동작 포함) · 이미지 없음(.cm-noimg) · 학교 항목 박스형(.cm-school-item) · 진단 유도 배너(.cm-diag-banner, 남색 · 밝은) · Page Bottom(.cm-page-bottom) · 직업 카드(.cm-job-card). 스타일가이드 21 구역에 견본 · 코드 보기 추가(이미지 없음 · 직업 카드 견본 상자는 바탕색 없이 선만) |
| 2026-12-30 | UIUX디자인부 | 스타일가이드 · `krds-custom.css` | 스타일가이드 전체 점검 — Figma 문구 차이 반영(브랜드 색상에서 파랑 묶음 빠짐 · 21 구역 설명), 버튼 primary · secondary 색 변수를 Figma처럼 primary로 연결(값은 같음), 1920 견본(헤더 · 푸터 · 페이지 타이틀)이 구역 끝까지 붙지 않던 오류 수정, 견본 안 id 겹침 · 파비콘 404 정리 |
| 2026-12-30 | UIUX디자인부 | `krds-custom.css` · `kr/css/common.css` · `kr/css/styleguide.css` | brand/blue 변수 없앰(KRDS primary와 같은 색) — `--krds-color-brand-blue-*` 선언을 지우고, 쓰던 곳(차트 색 · 버튼 white · 프로젝트 에셋 · 스타일가이드)을 모두 `--krds-color-light-primary-*`로 바꿈. 브랜드 노랑 · 투명은 그대로 |
| 2026-12-30 | UIUX디자인부 | 스타일가이드(`styleguide.html` · `kr/css/styleguide.css`) | 컬러에 CSS 변수 표기 — 원색 묶음 제목 옆에 변수 앞부분(`--krds-color-light-gray-{단계}` 등), 색 칸을 누르면 `var(--…)` 복사 · 마우스를 올리면 전체 이름. 컬러 끝에 「쓰임 변수 (semantic)」 표 추가(249개, 묶음 단추 15개 · 찾기 칸, 연결된 원색 · 값은 krds_tokens.css · krds-custom.css에서 자동으로 뽑음) |
| 2026-12-30 | UIUX디자인부 | 스타일가이드(`styleguide.html` · `kr/css/styleguide.css`) | 타이포 · 간격 · 모서리 표에 CSS 변수 칸 추가, 누르면 `var(--…)` 복사 — 글자 크기는 pc · mobile 변수 두 개(밑줄은 body, 타이틀 구분선은 heading, 버튼 글자는 label 변수와 같은 크기라 그 변수를 표기), 간격 `--krds-gap-N` · `--krds-padding-N` 등, 모서리 `--krds-button-radius-medium` 등. 변수 값이 표의 px와 같은지 생성할 때 확인 |
| 2026-12-30 | UIUX디자인부 | 스타일가이드(`styleguide.html`) | 탭 구역 소제목 「tab_wrap」을 「라인 탭」으로 바꿈 |
| 2026-12-30 | UIUX디자인부 | 스타일가이드(`styleguide.html`) | 탭바 구역 견본 4개(유형 탭 · 라인 탭 · 학교 상세 탭 · 학교 보기 본문 탭)에 코드 보기 · 코드 복사 추가 — 탭(aria-selected · aria-controls)과 탭 내용(role="tabpanel")을 잇는 마크업. 탭 전환 스크립트는 공통 JS에 없어 화면에서 붙인다고 적음 |
| 2026-12-30 | UIUX디자인부 | `tools/styleguide/` | 스타일가이드 생성 스크립트를 저장소에 올림 — `gen_sg.py` · `styleguide_base.css`(styleguide.html · styleguide.css), `gen_icon.py`(icon.css), `data/` 생성용 자료. 경로는 스크립트 위치 기준이라 어느 컴퓨터에서나 실행됨. styleguide.html · styleguide.css · icon.css는 손으로 고치지 말고 스크립트를 고쳐 다시 만든다 |
| 2026-12-30 | UIUX디자인부 | `kr/html/sub-layout.html` | 서브레이아웃에 본문 영역 추가 — 페이지 타이틀(cm-page-top) 아래 `<div class="inner cm-contents"><div class="cm-prose">…</div></div>`. 콘텐츠는 cm-prose 안에 발행된다. cm-contents · cm-prose 모양(CSS)은 아직 없음 |
| 2026-12-30 | UIUX디자인부 | `kr/css/common.css` · `kr/html/sub-layout.html` | 본문 영역 구조를 `<div class="cm-contents"><div class="inner cm-prose">…</div></div>`로 바꾸고(inner를 cm-prose 쪽으로), 공통 폭 규칙에 `.cm-contents .inner` 추가 — 본문 폭을 헤더 · 푸터 · 페이지 타이틀과 같게(최대 1440 + 좌우 여백 20) |

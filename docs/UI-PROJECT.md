# UI-PROJECT — 26-010 AI진로탐색 온라인서비스

이 프로젝트만의 특이사항과, 원본 파일을 불가피하게 고친 기록을 남기는 문서입니다. 공통 기준은 UI 공통 MD(작성 중)를 따르고, 이 문서에는 그 기준과 다른 점만 적습니다.

## 1. 프로젝트 개요

| 항목 | 내용 |
|---|---|
| 사업 | 충청남도교육청 인공지능직업교육센터 진로탐색 온라인 서비스 구축 |
| 범위 | 사용자 화면 (관리자 화면은 누리지음 CMS 기본 사용) |
| 기반 | KRDS 접근성·서비스 패턴 준수, 디자인 시스템은 WRDS 기반 프로젝트 스타일 |
| 서체 | Pretendard (Pretendard GOV 아님) |
| 대상 | 모바일 세로 화면 우선, 반응형 |

## 2. 이 프로젝트의 특이사항

- 폴더 구조: `vendor/krds/` · `public-ui/themes/krds-career/pub/`는 26-003 특수교육원 개발 서버 경로를 그대로 따릅니다(개발팀이 폴더째 복사). 퍼블리싱 HTML도 26-003 작업 서버처럼 `pub/kr/html/` 안에 둡니다(폴더째 같이 복사, 개발팀이 보고 누리지음 CMS 템플릿 · 콘텐츠로 옮김). 테마 이름은 `krds-career`입니다.
- KRDS 원본은 npm 공식 패키지(krds-uiux 1.1.0, 2026-12-29 받음)를 그대로 넣었습니다. scss · cdn · html · tokens 폴더는 빼고 css · js · fonts · img만 넣었습니다. 26-003 로컬 사본은 아이콘 경로가 data URI로 바뀐 수정본이라 쓰지 않았습니다.
- 아이콘: Figma 「미리보기」 페이지에서 보이는 레이어만 확인해 실제로 쓴 아이콘만 넣었습니다(2026-12-30).
  - `_common/resources/img/ico/` — KRDS 시스템 아이콘 12개(arrow-down·left·right·top, btn-more, close, copy, home, home_fill, open-new-window, play_fill, reset). Figma 컴포넌트를 SVG로 받아 배경을 빼고 색을 `currentColor`로 바꿈. 이름은 Figma `icon/이름` 그대로.
  - `_common/resources/img/ico/ph/` — Phosphor 60개 모양: 선 60개 + 채움(`_fill`) 43개 = 103개. 디자인 파일(WRDS) Phosphor 세트에서 그대로 SVG로 받음(색만 `currentColor`). 화살표처럼 채움 모양이 없는 아이콘은 세트에 있는 것만 넣음. 원본 라이선스 MIT(`Phosphor-LICENSE.txt`). 화면에서 쓴 5개(check, graduation-cap, minus, map-pin, arrow-right) + 비슷한 용도로 쓰일 49개. 2026-12-30 Figma 「프로젝트 스타일가이드」 아이콘 섹션에 있던 6개(chart-bar, certificate, calendar-blank, play-circle, share, megaphone, 선만) 추가 — 스타일가이드 Phosphor 표와 같은 목록.
  - `_common/resources/img/ico/krds/` — Figma 「프로젝트 스타일가이드」 05 아이콘의 KRDS 시스템 아이콘 157개 전체(2026-12-30). Figma 색 그대로 받음.
  - 부품은 `kr/css/icon.css`의 `.svg-icon.ico-이름`(KRDS와 같은 방식): KRDS 아이콘 `ico-{Figma 이름}`, Phosphor `ico-ph-{이름}`. 한 가지 색은 mask(글자색으로 칠함), 여러 색 · 정해진 색 19개(국기 · 상태 아이콘 등)는 그림 그대로. KRDS output.css에 같은 이름이 있는 15개(calendar · call · facebook · filter · flag · instagram · join · logout · reset · scrap · setting · share · upload · view-mode · youtube)는 Figma 그림으로 덮어씀. 위 12개(`ico/` 바로 아래)는 common.css가 화살표 · 홈 모양에 직접 씀.
  - 화면에 직접 그려 넣은 아이콘은 같은 모양의 등록 아이콘으로 대체: CaretRight·ph-caret-right·다음 단계 화살표 → `arrow-right`, 펼침 표시 → `arrow-down`, 홈 → `home_fill`, 체크 → `ph-check`, MapPin → `ph-map-pin`, 버튼 안 화살표 → `ph-arrow-right`.
  - 새 아이콘이 필요하면 Figma 규칙대로 KRDS 아이콘 → Phosphor 순서로 찾고, 공식 패키지가 아니라 디자인 파일 세트에서 SVG로 받아 추가합니다. 선 · 채움은 세트에 실제로 있는 것만 넣습니다.
- 서체 Pretendard: npm 공식 패키지 `pretendard` 1.3.9(OFL-1.1)의 `dist/web/static/woff2-subset`에서 디자인에서 쓰는 굵기 4개(Regular 400 · Bold 700 · ExtraBold 800 · Black 900 — Black은 메인 · 푸터 큰 문구)만 `_common/resources/font/`에 넣었습니다(라이선스 `Pretendard-LICENSE.txt` 함께 보관). 굵기가 추가되면 같은 패키지에서 해당 파일을 받아 넣고 `krds-base.css`에 `@font-face`를 더합니다. KRDS의 Pretendard GOV와 같은 subset 방식입니다.
- `krds-base.css`·`krds-base.js`·`krds-display.js`는 26-003 퍼블리싱의 KRDS 기본 보정 파일을 그대로 가져왔습니다(사업 디자인이 아닌 KRDS 사이트 공통 보정).
- 이벤트 페이지(MBTI 직업 탐색, 진로 행운 타로)는 사이트와 다른 별도 스타일이라 스타일은 `kr/css/event-*.css`로 따로 둡니다. 화면은 `pub/kr/html/event/`에 두고, 서버에서 별도 틀을 쓸지는 개발팀과 정합니다.
- 서브 레이아웃은 강조형·강조형 타입2·기본형으로 나뉩니다. (자세한 값은 프로젝트 스타일 MD에 정리 예정)

- 간격 이름: Figma `gap` · `size-height` 변수 번호는 KRDS와 같습니다(2026-12-30 Figma에서 KRDS 번호로 이름을 맞춤). KRDS에 없는 단계는 Figma `gap/10px` · `size-height/28px`, CSS `--krds-gap-10px` · `--krds-size-height-28px`입니다.

## 3. 원본 수정 기록

KRDS 원본(`vendor/krds/`), KRDS 기본 보정(`krds-base.*`) 등 원본 파일을 불가피하게 고쳤을 때만 적습니다.

| 날짜 | 파일 경로 | 수정 이유 | 변경 내용 | 기준 버전 | 작업자 |
|---|---|---|---|---|---|
| 2026-12-30 | `_common/resources/css/krds-base.css` | 이 사업은 Pretendard GOV가 아닌 Pretendard를 씀 | Pretendard GOV `@font-face` 3개를 지우고 Pretendard `@font-face`로 바꿈 — 디자인에서 쓰는 굵기 4개(400·700·800·900)만 선언(`../font/Pretendard-*.subset.woff2`). `:root`에서 `--krds-typo-font-type`을 `"Pretendard"`로 지정 | krds-uiux 1.1.0 · 26-003 krds-base.css | UIUX디자인부 |

## 4. 원본 개선 후보

여러 프로젝트에 쓸 만하지만 이번 작업에서 원본을 고치지 않고 남겨 두는 항목입니다.

| 날짜 | 대상 | 내용 |
|---|---|---|
| | | |

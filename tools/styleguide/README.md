# 스타일가이드 생성 스크립트

`kr/html/styleguide/styleguide.html`, `kr/css/styleguide.css`, `kr/css/icon.css`는 이 폴더의 스크립트로 만듭니다.
**세 파일은 손으로 고치지 말고**, 아래 원본을 고친 뒤 다시 만드세요. 손으로 고친 내용은 다음에 다시 만들 때 사라집니다.

| 파일 | 하는 일 |
|---|---|
| `gen_sg.py` | 스타일가이드 HTML을 만들고, `styleguide_base.css` 뒤에 견본 상태(hover · pressed · focus) 규칙을 붙여 `styleguide.css`를 만든다 |
| `styleguide_base.css` | 스타일가이드 화면 전용 CSS 원본 |
| `gen_icon.py` | `_common/resources/img/ico/`의 SVG로 `icon.css`를 만들고, 색 아이콘 · 이름 겹침 목록을 `data/icon_meta.json`에 적는다 |
| `data/` | 색 묶음(`sg_color_groups.txt`), KRDS · Phosphor 아이콘 순서, 구역 제목 · 설명(`sg_headers.json`) |

## 다시 만들기

Python 3.10 이상만 있으면 됩니다(추가 설치 없음). 어느 폴더에서 실행해도 됩니다.

```bash
python3 tools/styleguide/gen_icon.py   # 아이콘을 더하거나 뺐을 때만
python3 tools/styleguide/gen_sg.py
```

`gen_sg.py`는 끝에 `var check []`를 출력합니다. 목록이 비어 있지 않으면 표에 적은 CSS 변수가 없거나 값이 px와 다르다는 뜻이니 확인하세요.

변수 표(쓰임 변수 · 타이포 · 간격 · 모서리)의 값은 `vendor/krds/css/token/krds_tokens.css`와 `_common/resources/css/krds-custom.css`에서 읽어 오므로, 두 파일을 고친 뒤 다시 만들면 표도 맞춰집니다.

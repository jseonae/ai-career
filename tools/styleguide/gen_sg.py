# -*- coding: utf-8 -*-
"""스타일가이드 페이지(kr/html/styleguide/styleguide.html) + 화면 전용 CSS 생성기 — 사용법은 같은 폴더 README.md"""
import json, re, os, html
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
# Python 3.10 · 3.11은 f-string {} 안에 백슬래시를 못 씀 → 따옴표가 든 조각은 미리 둔다
ACTIVE_CLS = ' class="active"'
TABIDX_OFF = ' tabindex="-1"'

ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))  # 저장소 맨 위
PUB = ROOT + '/public-ui/themes/krds-career/pub'
P = '/public-ui/themes/krds-career/pub'
OUT_HTML = PUB + '/kr/html/styleguide/styleguide.html'
OUT_CSS = PUB + '/kr/css/styleguide.css'
E = html.escape

# ---------------------------------------------------------------- 공통 조각
def sec(num, slug, title, desc, body, wide=False, group=''):
    return f'''
      <!-- {num} {title} -->
      <section class="sg-sec{' sg-sec--wide' if wide else ''}" id="sg-{slug}" data-sg-group="{group}" aria-labelledby="sg-{slug}-tit">
        <div class="sg-sec-head">
          <h2 class="sg-sec-tit" id="sg-{slug}-tit" tabindex="-1"><i class="sg-sec-ico" aria-hidden="true"></i>{E(title)}</h2>
          <p class="sg-sec-desc">{E(desc)}</p>
        </div>
        <div class="sg-sec-body">{body}
        </div>
      </section>'''

def sub(title, desc, body, sid=None):
    d = f'\n            <p class="sg-sub-desc">{E(desc)}</p>' if desc else ''
    i = f' id="{sid}"' if sid else ''
    t = ' tabindex="-1"' if sid else ''
    return f'''
          <div class="sg-sub"{i}>
            <h3 class="sg-sub-tit"{t}>{E(title)}</h3>{d}
            {body}
          </div>'''

def size_tit(t, use=None):
    u = f'<span class="sg-use"> · 사용 {use}곳</span>' if use else ''
    return f'<h4 class="sg-size-tit">{E(t)}{u}</h4>'

def table(heads, rows, cls=''):
    th = ''.join(f'<th scope="col">{E(h)}</th>' for h in heads)
    tr = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table class="sg-table {cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'

def grid(cols, head, rows, box_cls='', first='24rem'):
    """상태 표 : head = [첫 칸 제목, 상태1, ...] / rows = [(라벨html, [셀html...])]"""
    style = f'grid-template-columns:{first} repeat({cols},minmax(0,1fr))'
    h = ''.join(f'<span class="sg-grid-th">{E(x)}</span>' for x in head)
    b = ''
    for lab, cells in rows:
        b += f'<div class="sg-grid-lab">{lab}</div>' + ''.join(f'<div class="sg-grid-cell">{c}</div>' for c in cells)
    return f'<div class="sg-box {box_cls}"><div class="sg-grid" style="{style}">{h}{b}</div></div>'

def lab(name, use=None):
    u = f'<span class="sg-use">사용 {use}곳</span>' if use else ('' if use is None else '<span class="sg-use">사용 안 함</span>')
    return f'<strong>{E(name)}</strong>{u}'

# ---------------------------------------------------------------- 코드 블록 (복사용)
def code_block(code, note='', title='코드 보기'):
    n = f'<p class="sg-code-note">{note}</p>' if note else ''
    return (f'<details class="sg-code"><summary>{title}</summary><div class="sg-code-body">{n}'
            f'<button type="button" class="krds-btn tertiary navy xsmall sg-copy" data-sg-copy-target="pre">코드 복사</button>'
            f'<pre><code>{E(code.strip())}</code></pre></div></details>')

# ---------------------------------------------------------------- 01 컬러
GROUPS = [
 ('그레이 색상 (gray color)', '글자, 테두리, 바탕에 쓰는 회색이다. KRDS 회색(gray), 블루그레이(bluegray), 프로젝트 회색(navygray) 세 가지가 등록되어 있다.', [0,1,2]),
 ('프라이머리 색상 (primary color)', '주요 버튼, 링크, 강조에 쓰는 대표 색이다. KRDS 파랑을 쓴다.', [3]),
 ('세컨더리 색상 (secondary color)', 'primary를 보조하는 색이다.', [4]),
 ('포인트 색상 (point color)', '주목이 필요한 곳에만 제한적으로 쓰는 강조 색이다.', [5]),
 ('시스템 색상 (system color)', '상태를 알리는 색이다. 위험(danger), 주의(warning), 성공(success), 정보(information).', [6,7,8,9]),
 ('그래픽 · 알파 (graphic · alpha)', '그래픽 요소용 색(graphic)과 투명도가 있는 검정·흰색(alpha)이다.', [10,11,12]),
 ('브랜드 색상 (brand color)', '이 사이트의 대표 색이다. 노랑(yellow)은 사이트 포인트 색으로 따로 둔다.', [14,15]),
 ('차트 색상 (chart color)', '그래프에 쓰는 5색 조합 네 가지다.', [16,17,18,19]),
]
STRIPS_RAW = open(os.path.join(DATA, 'sg_color_groups.txt')).read().strip().split('\n')

def lum(hexc):
    h = hexc.lstrip('#')[:6]
    r, g, b = (int(h[i:i+2], 16)/255 for i in (0, 2, 4))
    f = lambda c: c/12.92 if c <= .03928 else ((c+.055)/1.055)**2.4
    return .2126*f(r)+.7152*f(g)+.0722*f(b)

# ---- 변수 이름 : krds_tokens.css + krds-custom.css 의 :root 선언을 읽어 원색 · 쓰임 변수를 풀어 둔다
def _root_decls():
    d = {}
    for f in (ROOT + '/vendor/krds/css/token/krds_tokens.css', PUB + '/_common/resources/css/krds-custom.css'):
        css = re.sub(r'/\*.*?\*/', '', open(f).read(), flags=re.S)
        for blk in re.findall(r':root\s*\{([^{}]*)\}', css):
            for k, v in re.findall(r'(--[a-z0-9-]+)\s*:\s*([^;]+);', blk):
                d[k] = v.strip()
    return d
DECLS = _root_decls()

def resolve(name, seen=0):
    """변수 → (마지막 원색 변수 이름, 값)"""
    v = DECLS.get(name)
    if v is None or seen > 12: return None, None
    m = re.fullmatch(r'var\((--[a-z0-9-]+)\)', v)
    if m:
        last, val = resolve(m.group(1), seen + 1)
        return (last or m.group(1)), val
    return None, v


VAR_CHECK = []
def vcopy(name, px=None, small=False):
    """변수 이름 칩 : 누르면 var(--…) 복사. px를 주면 실제 값과 맞는지 기록"""
    if name not in DECLS: VAR_CHECK.append(('없음', name)); return '<span class="sg-var-none">—</span>'
    if px is not None:
        _, val = resolve(name)
        m = re.fullmatch(r'([\d.]+)(rem|px)', (val or '').strip())
        got = (float(m.group(1)) * (10 if m.group(2) == 'rem' else 1)) if m else None
        if got is None or abs(got - px) > .01: VAR_CHECK.append(('값 다름', name, val, px))
    code = f'var({name})'
    return (f'<button type="button" class="sg-var-copy{" sg-var-copy--sm" if small else ""}" data-sg-copy="{E(code)}" '
            f'data-sg-msg="변수를 복사했습니다." title="누르면 {E(code)} 복사"><code>{E(name)}</code></button>')
VAR_HINT = '<p class="sg-copy-hint sg-copy-hint--top">변수 이름을 누르면 <code>var(--krds-…)</code>가 복사된다.</p>'

TYPE_EN = {'R': 'realistic', 'I': 'investigative', 'A': 'artistic', 'S': 'social', 'E': 'enterprising', 'C': 'conventional'}
def var_of(name, k):
    """색 묶음 이름 + 칸 이름 → (변수 앞부분 표기, 칸의 전체 변수 이름)"""
    if name.startswith('color/type/'):
        part = 'main' if '/main' in name else 'text'
        return f'--krds-color-type-{{유형}}-{part}', f'--krds-color-type-{TYPE_EN[k.split()[-1]]}-{part}'
    base = name.split(' · ')[0].replace('color/', '--krds-color-').replace('/', '-')
    key = '{이름}' if ('alpha' in name) else ('{번호}' if '/chart/' in name else '{단계}')
    return f'{base}-{key}', f'{base}-{k}'

MISSING_VARS = []
def strip(raw):
    parts = raw.split('|')
    name, rest = parts[0], parts[1:]
    steps = ''
    prefix = ''
    for i in range(0, len(rest), 2):
        k, v = rest[i], rest[i+1]
        prefix, var = var_of(name, k)
        if var not in DECLS: MISSING_VARS.append(var)
        m = re.match(r'(#[0-9A-F]{6})(?: (\d+)%)?', v)
        hx, pct = m.group(1), m.group(2)
        a = int(pct)/100 if pct else 1
        base = (7, 30, 61) if name.endswith('white') else (255, 255, 255)  # 흰색 알파는 어두운 상자 위
        rgb = [int(hx[1+2*n:3+2*n], 16)*a + base[n]*(1-a) for n in range(3)]
        dark = lum('#%02X%02X%02X' % tuple(round(c) for c in rgb)) < 0.36
        bg = hx if a == 1 else f'rgb({int(hx[1:3],16)} {int(hx[3:5],16)} {int(hx[5:7],16)} / {pct}%)'
        code = f'var({var})'
        steps += (f'<li class="sg-step{" is-dark" if dark else ""}" style="background:{bg}">'
                  f'<button type="button" class="sg-step-btn" data-sg-copy="{E(code)}" data-sg-msg="변수를 복사했습니다." data-sg-tip="{E(code)}">'
                  f'<span class="sg-step-k">{E(k)}</span><span class="sg-step-v">{E(v)}</span>'
                  f'<span class="sr-only">, {E(var)} 복사</span></button></li>')
    dark_box = ' sg-strip--on-dark' if name.endswith('white') else ''
    return (f'<div class="sg-strip{dark_box}"><p class="sg-strip-tit">{E(name)} <code class="sg-var-chip">{E(prefix)}</code></p>'
            f'<ul class="sg-steps">{steps}</ul></div>')

SEM_GROUPS = [('text', '글자'), ('surface', '바탕(surface)'), ('background', '배경'), ('border', '테두리'), ('divider', '구분선'),
              ('icon', '아이콘'), ('button', '버튼'), ('link', '링크'), ('input', '입력'), ('element', '요소'), ('action', '동작'),
              ('graphic', '그래픽'), ('alpha', '알파'), ('toast', '토스트'), ('chart', '차트')]

def sem_body():
    by = {g: [] for g, _ in SEM_GROUPS}
    for n in DECLS:
        m = re.match(r'--krds-light-color-([a-z]+)-', n)
        if m and m.group(1) in by: by[m.group(1)].append(n)
    tabs, panels = '', ''
    for i, (g, lab_) in enumerate(SEM_GROUPS):
        rows = ''
        for n in by[g]:
            prim, val = resolve(n)
            val = val or ''
            short = prim.replace('--krds-color-light-', '').replace('--krds-color-', '') if prim else '—'
            hx = val.upper() if re.fullmatch(r'#[0-9a-fA-F]{3,8}', val) else val
            code = f'var({n})'
            rows += (f'<tr data-sg-var="{E(n)} {E(short)} {E(hx.lower())}"><td><span class="sg-var-sw" style="background:{E(val)}"></span>'
                     f'<code>{E(n)}</code></td><td><code>{E(short)}</code></td><td>{E(hx)}</td>'
                     f'<td><button type="button" class="krds-btn tertiary navy xsmall" data-sg-copy="{E(code)}" data-sg-msg="변수를 복사했습니다.">'
                     f'복사<span class="sr-only"> {E(n)}</span></button></td></tr>')
        on = i == 0
        tabs += (f'<li><button type="button" class="sg-var-tab" id="sg-var-tab-{g}" aria-pressed="{"true" if on else "false"}" '
                 f'data-sg-var-tab="{g}">{E(lab_)}<span class="sg-var-cnt">{len(by[g])}</span></button></li>')
        panels += (f'<div class="sg-var-panel" data-sg-var-panel="{g}"{"" if on else " hidden"}>'
                   f'<p class="sg-var-gtit">{E(lab_)} <span>{len(by[g])}</span></p>'
                   f'<table class="sg-var-table"><caption class="sr-only">{E(lab_)} 쓰임 변수 {len(by[g])}개</caption>'
                   '<colgroup><col style="width:44%"><col style="width:26%"><col style="width:16%"><col></colgroup>'
                   '<thead><tr><th scope="col">쓰임 변수</th><th scope="col">연결된 원색</th><th scope="col">값</th><th scope="col">복사</th></tr></thead>'
                   f'<tbody>{rows}</tbody></table></div>')
    total = sum(len(v) for v in by.values())
    return ('<div class="sg-box sg-var">'
            '<div class="sg-var-top"><ul class="sg-var-tabs" aria-label="쓰임 변수 묶음">' + tabs + '</ul>'
            '<div class="sg-var-search"><label for="sg-var-q" class="sr-only">변수 이름 · 원색 · 값으로 찾기</label>'
            '<input type="search" id="sg-var-q" class="krds-input small" placeholder="변수 이름 · 원색 · 값으로 찾기 (예: primary)" autocomplete="off"></div></div>'
            + panels +
            '<p class="sg-var-empty" hidden>찾는 변수가 없습니다.</p>'
            '<p class="sg-var-status sr-only" role="status" aria-live="polite"></p>'
            f'<p class="sg-copy-hint">모두 {total}개. 찾기 칸에 적으면 모든 묶음에서 찾는다. 값과 연결은 krds_tokens.css · krds-custom.css에서 뽑았다.</p>'
            '</div>'), total

def color_body():
    b = ('<p class="sg-copy-hint sg-copy-hint--top">색 칸을 누르면 변수(<code>var(--krds-color-…)</code>)가 복사된다. '
         '묶음 제목 옆은 변수 앞부분이고, <code>{단계}</code> 자리에 칸의 숫자를 넣는다.</p>')
    for t, d, idx in GROUPS:
        b += sub(t, d, '<div class="sg-box sg-box--img sg-strips">' + ''.join(strip(STRIPS_RAW[i]) for i in idx) + '</div>')
    b += sub('흥미 유형 색상 (type color)', '흥미 유형 여섯 가지를 구분하는 색이다. 대표색(main)은 그래프 점 같은 색 면에, 글자색(text)은 흰 바탕 위 글자에 쓴다.',
             '<div class="sg-box sg-box--img sg-strips">' + strip(STRIPS_RAW[20]) + strip(STRIPS_RAW[21]) + '</div>')
    body, total = sem_body()
    b += sub('쓰임 변수 (semantic)', '화면에서는 원색보다 쓰임 변수를 쓴다. 쓰임 변수는 원색을 가리키므로 원색이 바뀌면 함께 바뀐다. '
             '묶음을 고르거나 찾기 칸에 이름 · 원색 · 값을 적어 찾는다.', body, sid='sg-color-semantic')
    return b

# ---------------------------------------------------------------- 02 타이포
PC_TOKENS = set(re.findall(r'--krds-pc-font-size-[a-z-]+', open(ROOT+'/vendor/krds/css/token/krds_tokens.css').read()
                + open(PUB+'/_common/resources/css/krds-custom.css').read()))
TYPO = [
 ('Display', '화면에서 가장 큰 글자로, 배너처럼 눈에 띄어야 하는 곳에 쓴다.', 'display',
  [('large',60,44,800,130,1),('medium',44,32,800,130,1),('small',36,28,800,130,1)]),
 ('Heading', '페이지와 영역의 제목에 쓴다.', 'heading',
  [('xlarge',40,28,700,130,1),('large',32,24,700,130,1),('medium-large',28,22,700,130,0),('medium',24,22,700,130,0),('small',19,19,700,130,0),('xsmall',17,17,700,130,0),('xxsmall',15,15,700,130,0)]),
 ('Body', '본문과 기본 콘텐츠에 쓴다. 굵기는 Regular와 Bold 두 가지다.', 'body',
  [('large',19,19,400,150,0),('medium',17,17,400,150,0),('small',15,15,400,150,0),('xsmall',13,13,400,150,0),('xxsmall',11,11,400,150,0),
   ('large-bold',19,19,700,150,0),('medium-bold',17,17,700,150,0),('small-bold',15,15,700,150,0),('xsmall-bold',13,13,700,150,0),('xxsmall-bold',11,11,700,150,0)]),
 ('Label', '입력 필드, 셀렉트 같은 컴포넌트 안의 글자에 쓴다.', 'label',
  [('large',19,19,400,150,0),('medium',17,17,400,150,0),('small',15,15,400,150,0),('xsmall',13,13,400,150,0)]),
 ('Navigation', '헤더 메뉴와 탐색 영역의 글자에 쓴다.', 'navigation',
  [('title-medium',24,22,700,150,0),('title-small',19,19,700,150,0),('depth-medium-bold',17,17,700,150,0),('depth-medium',17,17,400,150,0),('depth-small-bold',15,15,700,150,0),('depth-small',15,15,400,150,0)]),
 ('Underline', '밑줄이 있는 링크 글자에 쓴다.', 'underline',
  [('large',19,19,400,150,0),('medium',17,17,400,150,0),('small',15,15,400,150,0),('xsmall',13,13,400,150,0)]),
 ('Button', '버튼 글자에 쓴다.', 'button',
  [('large',17,17,700,150,0),('medium',15,15,700,150,0),('small',15,15,700,150,0),('xsmall',13,13,700,150,0)]),
 ('Title-divider', '굵기가 Regular인 큰 글자 스타일이다.', 'title-divider',
  [('large',40,28,400,130,0),('medium',28,22,400,130,0)]),
]

def fs(group, size, px):
    base = size.replace('-bold', '') if group == 'body' else size
    tok = f'--krds-pc-font-size-{group}-{base}'
    return f'var({tok})' if tok in PC_TOKENS else f'{px/10:g}rem'

TYPO_ALIAS = {'underline': 'body', 'title-divider': {'large': 'heading-xlarge', 'medium': 'heading-medium-large'}}
def typo_var_base(g, size):
    """글자 스타일 → 변수 이름의 뒷부분. 밑줄 · 타이틀 구분선은 전용 변수가 없어 같은 크기의 body · heading 변수를 쓴다"""
    if g == 'body': return f'body-{size.replace("-bold", "")}', None
    if g == 'underline': return f'body-{size}', 'body와 같은 크기'
    if g == 'title-divider': return TYPO_ALIAS[g][size], 'heading과 같은 크기'
    if g == 'button': return {'large': 'label-medium', 'medium': 'label-small', 'small': 'label-small', 'xsmall': 'label-xsmall'}[size], 'label과 같은 크기'
    return f'{g}-{size}', None

def typo_vars(g, size, pc, mo):
    base, note = typo_var_base(g, size)
    n = f'<span class="sg-var-note">{note}</span>' if note else ''
    return vcopy(f'--krds-pc-font-size-{base}', pc, True) + vcopy(f'--krds-mobile-font-size-{base}', mo, True) + n

def typo_body():
    font_tbl = table(['굵기', 'Font weight', '쓰는 곳'], [
        ['Regular', '400', 'body · label · navigation · underline'],
        ['Bold', '700', 'heading · body-bold · navigation-bold · button'],
        ['ExtraBold', '800', 'display']])
    b = VAR_HINT + sub('서체 (Font family)', '모든 글자에 Pretendard를 쓴다. 굵기는 세 가지다.',
            '<div class="sg-box sg-box--img sg-font"><p class="sg-font-name">Pretendard</p>'
            '<p class="sg-font-sample">가나다라마바사 ABCDEFG abcdefg 0123456789</p></div>' + font_tbl)
    for t, d, g, rows in TYPO:
        samples = ''
        for (s, pc, mo, w, lh, ls) in rows:
            u = ';text-decoration:underline' if g == 'underline' else ''
            samples += (f'<p class="sg-typo-sample" style="font-size:{fs(g, s, pc)};font-weight:{w};'
                        f'line-height:{lh}%;letter-spacing:{ls/10:g}rem{u}">{g}-{s}</p>')
        cls = ' sg-typo-samples--2col' if g == 'body' else ''
        tbl = table(['Style', '변수 (pc · mobile)', 'Size(pc)', 'Size(mobile)', 'Font weight', 'Line height', 'Letter spacing'],
                    [[s, typo_vars(g, s, pc, mo), pc, mo, w, f'{lh}%', f'{ls}px'] for (s, pc, mo, w, lh, ls) in rows], 'sg-table--typo')
        b += sub(t, d, f'<div class="sg-box sg-box--img sg-typo-samples{cls}">{samples}</div>' + tbl)
    return b

# ---------------------------------------------------------------- 03 간격 · 04 모서리
def bar(px):
    return f'<span class="sg-bar" style="width:{px/10:g}rem"></span>'

def tok_css(t):
    """Figma 변수 이름 → CSS 변수 이름 (gap/3 → --krds-gap-3, button/radius/medium → --krds-button-radius-medium)"""
    return '--krds-' + t.replace('/', '-')

def spacing_body():
    gap = [('gap/1',2,38),('gap/2',4,82),('gap/3',8,66),('gap/10px',10,39),('gap/4',12,19),('gap/5',16,18),('gap/6',20,14),('gap/7',24,19),('gap/8',32,11),('gap/9',40,5),('gap/10',48,8)]
    pad = [('padding/1',2,34),('padding/2',4,18),('padding/3',8,58),('padding/4',10,33),('padding/5',12,87),('padding/6',16,69),('padding/7',20,78),('padding/8',24,34),('padding/9',32,19),('padding/10',40,25),('padding/11',48,14),('padding/12',64,6),('padding/13',80,4),('padding-layout/page-side',240,16),('button/padding/medium',20,32),('button/padding/large',32,8)]
    H = ['Token', 'CSS 변수', 'Value', '미리보기', '사용 횟수']
    b = VAR_HINT + sub('요소 사이 간격 (gap)', '요소와 요소 사이를 띄우는 값이다. 변수 gap/N에 연결되어 있다.',
            table(H, [[t, vcopy(tok_css(t), v), f'{v}px', bar(v), f'{n}곳'] for t, v, n in gap], 'sg-table--token sg-table--var'))
    b += sub('안쪽 여백 (padding)', '상자 안쪽의 여백 값이다. 변수 padding/N과 화면 좌우 여백, 버튼 전용 변수에 연결되어 있다.',
             table(H, [[t, vcopy(tok_css(t), v), f'{v}px', bar(v), f'{n}곳'] for t, v, n in pad], 'sg-table--token sg-table--var'))
    b += sub('새로 등록한 변수', 'padding 변수가 40px까지만 있어 gap과 같은 단계로 세 개를 더했고, 화면 좌우 여백을 변수로 만들었다.',
             table(['Token', 'CSS 변수', 'Value', '쓰는 곳'], [[t, vcopy(tok_css(t), int(v[:-2])), v, u] for t, v, u in [
                 ('padding/11', '48px', '푸터 위아래, 유형 설명 칸, 직업 리스트 들여쓰기'),
                 ('padding/12', '64px', '본문 아래 여백'),
                 ('padding/13', '80px', '결과지 본문 좌우, 더보기 아래'),
                 ('padding-layout/page-side', '240px', '화면 좌우 여백 (1920 화면에서 콘텐츠 폭 1440)')]], 'sg-table--note sg-table--var'))
    return b

def radius_body():
    rad = [('button/radius/medium',2,27),('button/radius/large',2,4),('tag/radius',2,14),('chip/radius',2,7),('select/radius',2,4),('input/radius',2,1),('radius/small2',4,1)]
    b = VAR_HINT + sub('기준', '누르거나 입력하는 컨트롤(버튼, 입력 필드, 셀렉트, 칩, 태그)은 2px, 내용을 담는 상자(컨테이너)는 0px로 맞춘다.',
            '<div class="sg-box sg-box--img sg-radius-basis">'
            '<figure><span class="sg-radius" style="border-radius:0.2rem"></span><figcaption>컨트롤 · 2px</figcaption></figure>'
            '<figure><span class="sg-radius" style="border-radius:0"></span><figcaption>컨테이너 · 0px</figcaption></figure></div>')
    b += sub('사용한 모서리 변수', '컴포넌트마다 전용 변수가 있고 값은 모두 2px이다. 4px은 결과지의 badge 한 곳에만 있다.',
             table(['Token', 'CSS 변수', 'Value', '미리보기', '사용 횟수'],
                   [[t, vcopy(tok_css(t), v), f'{v}px', f'<span class="sg-radius" style="border-radius:{v/10:g}rem"></span>', f'{n}곳'] for t, v, n in rad], 'sg-table--token sg-table--var'))
    return b

# ---------------------------------------------------------------- 05 아이콘
ICON_META = json.load(open(os.path.join(DATA, 'icon_meta.json')))

def icon_tag(n):
    return f'<i class="svg-icon ico-{n}" aria-hidden="true"></i>'

def icon_cell(n):
    code = icon_tag(n)
    return (f'<li><button type="button" class="sg-icon-btn" data-sg-copy="{E(code)}" title="누르면 코드 복사">'
            f'{code}<span class="sg-icon-name">ico-{n}</span><span class="sr-only"> 코드 복사</span></button></li>')

def icon_body():
    order = json.load(open(os.path.join(DATA, 'krds_order.json')))
    usage = code_block(
        '<!-- 장식 아이콘 (옆에 글자가 있을 때) -->\n'
        '<button type="button" class="krds-btn tertiary navy medium"><i class="svg-icon ico-search" aria-hidden="true"></i>검색</button>\n\n'
        '<!-- 아이콘만 있는 버튼 : 뜻을 숨김 글자로 -->\n'
        '<button type="button" class="krds-btn icon border small"><i class="svg-icon ico-arrow-down" aria-hidden="true"></i><span class="sr-only">펼치기</span></button>\n\n'
        '<!-- 크기 · 색 바꾸기 (CSS) -->\n'
        '.my-area .svg-icon { width: 2rem; height: 2rem; background-color: var(--krds-light-color-icon-primary); }',
        '부품은 KRDS와 같은 &lt;i class="svg-icon ico-이름"&gt;이다. 크기는 기본 24px이고 width · height로, 색은 background-color로 바꾼다. '
        '여러 색 아이콘(' + ' · '.join('ico-' + c for c in ICON_META['color']) + ')은 그림 색 그대로 나온다.',
        '쓰는 법 · 코드 보기')
    cells = ''.join(icon_cell(n) for n in order)
    b = sub('시스템 아이콘 (KRDS)', '시스템 아이콘은 화면에서 주요 기능과 정보를 직관적으로 전달하여 사용자 경험의 일관성을 유지하는 데 중요한 역할을 한다.',
            usage + f'<p class="sg-copy-hint">아이콘을 누르면 코드(&lt;i class="svg-icon …"&gt;)가 복사된다.</p>'
            f'<div class="sg-box sg-box--img"><ul class="sg-icon-grid">{cells}</ul></div>', 'sg-icon-krds')
    ph = open(os.path.join(DATA, 'ph_order.txt')).read().strip().split(',')
    rows = [[icon_tag(n), f'icon/{n}',
             f'<code class="sg-inline-code">{E(icon_tag(n))}</code>'
             f'<button type="button" class="krds-btn tertiary navy xsmall sg-copy" data-sg-copy="{E(icon_tag(n))}">복사</button>'] for n in ph]
    b += sub('Phosphor 아이콘', '프로젝트에서 쓰는 Phosphor 아이콘 목록이다. 이름이 icon/ph-로 시작한다.',
             table(['아이콘', '이름', '코드'], rows, 'sg-table--icon'), 'sg-icon-ph')
    return b

# ---------------------------------------------------------------- 06 버튼
STATES4 = ['기본 · default', '마우스 올림 · hover', '누름 · pressed', '비활성 · disabled']
ST = ['', ' sg-hover', ' sg-pressed']

def btn(cls, st, txt='버튼'):
    if st == 3:
        return f'<button type="button" class="krds-btn {cls}" disabled>{txt}</button>'
    return f'<button type="button" class="krds-btn {cls}{ST[st]}">{txt}</button>'

def button_body():
    var = [('primary · default · large','primary large',1),('primary · default · medium','primary medium',3),
           ('primary · navy · large','primary navy large',1),('primary · navy · medium','primary navy medium',1),
           ('primary · white · medium','primary white medium',1),('tertiary · navy · large','tertiary navy large',2),
           ('tertiary · navy · medium','tertiary navy medium',8),('tertiary · white · medium','tertiary white medium',3)]
    rows = [(lab(n, u), [btn(c, s) for s in range(4)]) for n, c, u in var]
    btn_code = '\n'.join(f'<button type="button" class="krds-btn {c}">버튼</button>  <!-- {n} -->' for n, c, u in var)
    b = sub('버튼 (button)', '쓴 변형은 여덟 가지다. 흰색(white) 버튼은 어두운 바탕 위에서 쓴다.',
            grid(4, ['Type · Color · Size'] + STATES4, rows, 'sg-box--navygray')
            + code_block(btn_code, '클래스 = krds-btn + 유형(primary · tertiary) + 색(없음 = 기본 파랑 · navy · white) + 크기(large · medium). '
                         '마우스 올림 · 누름 모양은 저절로 바뀐다. 비활성 → disabled. 페이지를 옮기는 링크면 &lt;a href="javascript:void(0);" class="krds-btn …"&gt;로 쓴다. '
                         '아이콘을 함께 쓸 때는 글자 앞에 &lt;i class="svg-icon ico-이름" aria-hidden="true"&gt;&lt;/i&gt;를 넣는다.'))
    ib = lambda s: (f'<button type="button" class="krds-btn icon border small{ST[s] if s < 3 else ""}"{" disabled" if s == 3 else ""}>'
                    f'<i class="svg-icon ico-arrow-down" aria-hidden="true"></i><span class="sr-only">펼치기</span></button>')
    b += sub('아이콘 버튼 (button_icon)', '아이콘만 있는 버튼이다. 직업 목록 항목의 펼치기·접기에 쓴다.',
             grid(4, ['Type · Size'] + STATES4, [(lab('tertiary · small', 10), [ib(s) for s in range(4)])])
             + code_block('<button type="button" class="krds-btn icon border small" aria-expanded="false">\n'
                          '  <i class="svg-icon ico-arrow-down" aria-hidden="true"></i><span class="sr-only">펼치기</span>\n</button>',
                          '아이콘만 있으므로 뜻을 sr-only 글자로 꼭 넣는다. 펼치기 · 접기 단추는 aria-expanded(false · true)와 숨김 글자(펼치기 · 접기)를 함께 바꾼다. '
                          '크기 : large · medium · small · xsmall. 비활성 → disabled.'))
    def lk(s):
        icon = '<i class="svg-icon ico-open-new-window" aria-hidden="true"></i>'
        if s == 3:
            return f'<a class="krds-btn link small disabled" aria-disabled="true">버튼{icon}</a>'
        extra = ['', ' sg-hover', ' sg-pressed', '', ' sg-visited'][s]
        return f'<a href="javascript:void(0);" class="krds-btn link small{extra}">버튼{icon}</a>'
    b += sub('텍스트 버튼 (button_link)', '글자만 있는 버튼이다.',
             grid(5, ['Type · Size'] + STATES4 + ['visited'], [(lab('default · small', 3), [lk(s) for s in range(5)])])
             + code_block('<!-- 같은 창 -->\n<a href="javascript:void(0);" class="krds-btn link small">버튼</a>\n\n'
                          '<!-- 새 창 -->\n<a href="javascript:void(0);" class="krds-btn link small" target="_blank" title="새 창 열림">버튼<i class="svg-icon ico-open-new-window" aria-hidden="true"></i></a>',
                          'href는 주소가 정해지면 실제 경로로 바꾼다. 새 창으로 여는 링크는 target="_blank"와 title="새 창 열림"을 함께 쓰고 새 창 아이콘을 붙인다. '
                          '비활성 → href를 빼고 class에 disabled, aria-disabled="true".'))
    return b

# ---------------------------------------------------------------- 07 태그 · 08 칩
def tag_body():
    def tg(size, s):
        return f'<div class="krds-tag-wrap {size}"><button type="button" class="krds-btn-tag{ST[s]}">#태그</button></div>'
    rows = [(lab('large', 0), [tg('large', s) for s in range(3)]), (lab('medium', 14), [tg('medium', s) for s in range(3)]),
            (lab('small', 0), [tg('small', s) for s in range(3)])]
    return sub('태그 (tag · Type=button)', '직업 상세와 직업 목록 항목에서 관련 정보를 묶어 보여 줄 때 쓴다.',
               grid(3, ['Size', '기본 · default', '마우스 올림 · hover', '누름 · pressed'], rows)
               + code_block('<div class="krds-tag-wrap medium">\n'
                            '  <button type="button" class="krds-btn-tag">#태그</button>\n'
                            '  <button type="button" class="krds-btn-tag">#태그</button>\n</div>',
                            '크기는 감싸는 .krds-tag-wrap 에 large · medium · small 가운데 하나를 쓴다(네 화면은 medium). '
                            '마우스 올림 · 누름 모양은 저절로 바뀐다. 누르면 다른 페이지로 가는 태그는 &lt;a href="javascript:void(0);" class="krds-btn-tag"&gt;로 쓴다.'))

N = {'n': 0}
def uid(p):
    N['n'] += 1
    return f'sg-{p}-{N["n"]}'

def chip(kind, size, st, txt):
    i = uid('chip')
    typ = 'radio' if kind == 'single' else 'checkbox'
    name = f' name="{i}-grp"' if typ == 'radio' else ''
    attr = ' checked' if st == 1 else (' disabled' if st == 2 else '')
    return (f'<div class="krds-form-chip {size}"><input type="{typ}" class="{typ}" id="{i}"{name}{attr}>'
            f'<label for="{i}">{txt}</label></div>')

def type_badge(t, mod=''):
    m = f' cm-type-badge--{mod}' if mod else ''
    return f'<img class="cm-type-badge{m}" src="{P}/kr/img/type/badge-{t}.png" alt="">'

TYPES = [('r', '현실형', 'R'), ('i', '탐구형', 'I'), ('a', '예술형', 'A'), ('s', '사회형', 'S'), ('e', '진취형', 'E'), ('c', '관습형', 'C')]

def chip_body():
    tc = lambda badge, on: (f'<button type="button" class="cm-type-chip" aria-pressed="{"true" if on else "false"}">'
                            f'{type_badge("r") if badge else ""}현실형</button>')
    b = sub('유형 칩 (프로젝트 컴포넌트)', '흥미 유형을 고르는 칩이다. 배지가 있는 것과 없는 것이 있다.',
            grid(2, ['배지', '기본', '선택'], [
                ('<strong>배지 있음</strong><span class="sg-use">사용 · 기본 6곳</span>', [tc(1, 0), tc(1, 1)]),
                ('<strong>배지 없음</strong><span class="sg-use">사용 · 선택 1곳</span>', [tc(0, 0), tc(0, 1)])])
            + code_block(f'''<!-- 배지 있음 -->
<button type="button" class="cm-type-chip" aria-pressed="false"><img class="cm-type-badge" src="{P}/kr/img/type/badge-r.png" alt="">현실형</button>
<!-- 배지 없음 -->
<button type="button" class="cm-type-chip" aria-pressed="false">현실형</button>''',
            '선택 → aria-pressed="true". 배지 그림은 badge-r · i · a · s · e · c 가운데 유형에 맞게 바꾼다(옆에 이름 글자가 있으므로 alt="").'))
    H = ['Size', '선택 안 함 · unchecked', '선택 · checked', '비활성 · disabled']
    for kind, t, d, txt in [('single', '싱글 칩 (chip__single · WRDS)', '하나만 고르는 칩이다. 네 화면에서는 쓰지 않았다.', '싱글칩'),
                            ('multi', '멀티 칩 (chip__multi · WRDS)', '여러 개를 고르는 칩이다. 네 화면에서는 쓰지 않았다.', '멀티칩')]:
        rows = [(f'<strong>{s}</strong>', [chip(kind, s, st, txt) for st in range(3)]) for s in ['large', 'medium', 'small']]
        b += sub(t, d, grid(3, H, rows) + code_block(chip_code(kind, txt), CHIP_NOTE[kind]))
    return b

CHIP_NOTE = {
    'single': '크기 : large · medium · small 가운데 하나를 클래스에 쓴다. 하나만 고르는 칩은 radio이고 같은 묶음은 name을 같게 둔다. 선택 → checked · 비활성 → disabled.',
    'multi': '크기 : large · medium · small 가운데 하나를 클래스에 쓴다. 여러 개를 고르는 칩은 checkbox. 선택 → checked · 비활성 → disabled.',
}

def chip_code(kind, txt):
    typ = 'radio' if kind == 'single' else 'checkbox'
    role = 'radiogroup' if kind == 'single' else 'group'
    name = ' name="chip-group-01"' if kind == 'single' else ''
    items = ''.join(f'''
  <div class="krds-form-chip medium">
    <input type="{typ}" class="{typ}" id="chip-0{k}"{name}{" checked" if k == 1 else ""}>
    <label for="chip-0{k}">{txt} {k}</label>
  </div>''' for k in (1, 2))
    return f'<div class="krds-check-area" role="{role}" aria-label="묶음 이름">{items}\n</div>'


# ---------------------------------------------------------------- 09~11 입력 · 날짜 · 셀렉트
FSTATES = ['default', 'focused', 'completed', 'error', 'disabled', 'view']
FLABEL = {'default': '기본 · default', 'focused': '포커스 · focused', 'completed': '입력 완료 · completed',
          'error': '오류 · error', 'disabled': '비활성 · disabled', 'view': '보기 전용 · view'}

def field(kind, size, st):
    i = uid(kind)
    err = ' is-error' if st == 'error' else ''
    lab_ = f'<div class="form-tit"><label for="{i}">레이블</label></div>'
    if kind == 'select':
        cls = {'completed': ' completed', 'error': ' is-error', 'focused': ' sg-focus', 'view': ' sg-view'}.get(st, '')
        dis = ' disabled' if st in ('disabled',) else ''
        ctl = (f'<select class="krds-form-select {size}{cls}" id="{i}"{dis}{TABIDX_OFF if st == "view" else ""}>'
               f'<option value="">선택해주세요.</option></select>')
        return f'<div class="form-group{err}">{lab_}<div class="form-conts">{ctl}</div></div>'
    ph = 'YYYY.MM.DD' if kind == 'date' else '내용을 입력하세요'
    filled = st in ('focused', 'completed', 'error', 'view')
    val = f' value="{ph}"' if filled else ''
    a = {'focused': ' sg-focused-input', 'disabled': ' disabled', 'view': ' readonly'}.get(st, '')
    cls = ' focus' if st == 'focused' else ''
    inp = f'<input type="text" class="krds-input {size}{cls}" id="{i}" placeholder="{ph}"{val}{a}>'
    if kind == 'date':
        dbtn = (f'<button type="button" class="krds-btn medium icon form-btn-datepicker"{" disabled" if st in ("disabled", "view") else ""}>'
                f'<span class="sr-only">달력 열기</span><i class="svg-icon ico-calendar" aria-hidden="true"></i></button>')
        return (f'<div class="form-group{err}">{lab_}<div class="form-conts calendar-conts">'
                f'<div class="calendar-input">{inp}{dbtn}</div></div></div>')
    dele = ''
    if st == 'focused':
        dele = ('<button type="button" class="krds-btn medium icon btn-delete-input"><span class="sr-only">입력 내용 지우기</span>'
                '<i class="svg-icon ico-del" aria-hidden="true"></i></button>')
    return f'<div class="form-group{err}">{lab_}<div class="form-conts btn-ico-wrap" data-delete="true">{inp}{dele}</div></div>'

def field_box(kind, size):
    cells = ''.join(f'<div class="sg-field"><span class="sg-grid-th">{FLABEL[s]}</span>{field(kind, size, s)}</div>' for s in FSTATES)
    return f'<div class="sg-box"><div class="sg-fields">{cells}</div></div>'

FIELD_NOTE = {
    'input': '상태 바꾸기 : 오류 → .form-group 에 is-error · 비활성 → input 에 disabled · 보기 전용 → input 에 readonly. 포커스 · 입력 완료 모양은 입력하면 저절로 바뀐다(지우기 단추도 글자가 있을 때만 보임). id · for는 화면마다 겹치지 않게 바꾼다.',
    'date': '상태 바꾸기 : 오류 → .form-group 에 is-error · 비활성 → input · 달력 단추에 disabled · 보기 전용 → input 에 readonly. 달력은 KRDS 날짜 선택(ui-script.js)이 붙인다. id · for는 화면마다 겹치지 않게 바꾼다.',
    'select': '상태 바꾸기 : 고른 뒤 → select 에 completed(개발에서 붙임) · 오류 → select 에 is-error · 비활성 → select 에 disabled. id · for는 화면마다 겹치지 않게 바꾼다.',
}

def field_code(kind, size):
    if kind == 'input':
        return f'''<div class="form-group">
  <div class="form-tit"><label for="input-01">레이블</label></div>
  <div class="form-conts btn-ico-wrap" data-delete="true">
    <input type="text" class="krds-input {size}" id="input-01" placeholder="내용을 입력하세요">
    <button type="button" class="krds-btn medium icon btn-delete-input"><span class="sr-only">입력 내용 지우기</span><i class="svg-icon ico-del" aria-hidden="true"></i></button>
  </div>
</div>'''
    if kind == 'date':
        return f'''<div class="form-group">
  <div class="form-tit"><label for="date-01">레이블</label></div>
  <div class="form-conts calendar-conts">
    <div class="calendar-input">
      <input type="text" class="krds-input {size}" id="date-01" placeholder="YYYY.MM.DD">
      <button type="button" class="krds-btn medium icon form-btn-datepicker"><span class="sr-only">달력 열기</span><i class="svg-icon ico-calendar" aria-hidden="true"></i></button>
    </div>
  </div>
</div>'''
    return f'''<div class="form-group">
  <div class="form-tit"><label for="select-01">레이블</label></div>
  <div class="form-conts">
    <select class="krds-form-select {size}" id="select-01">
      <option value="">선택해주세요.</option>
      <option value="1">항목 1</option>
      <option value="2">항목 2</option>
    </select>
  </div>
</div>'''

def fields_body(kind, t, d, sizes, uses={}):
    body = ''.join(size_tit(f'Size={s}', uses.get(s)) + field_box(kind, s)
                   + code_block(field_code(kind, s), FIELD_NOTE[kind], f'Size={s} 코드 보기') for s in sizes)
    return sub(t, d, body)

# ---------------------------------------------------------------- 12 라디오 · 13 체크박스
def check(kind, size, on, dis, txt):
    i = uid(kind)
    typ = 'radio' if kind == 'radio' else 'checkbox'
    name = f' name="{i}"' if typ == 'radio' else ''
    ind = ''
    if on == 2:
        ind = ' data-sg-indeterminate'
    attr = (' checked' if on == 1 else '') + (' disabled' if dis else '') + ind
    return (f'<div class="krds-form-check {size}"><input type="{typ}" id="{i}"{name}{attr}>'
            f'<label for="{i}">{txt}</label><div class="krds-form-check-cnt"><p class="krds-form-check-p">부가적인 설명이 들어갑니다.</p></div></div>')

def check_body(kind):
    if kind == 'radio':
        sizes, cols, txt = ['large', 'medium'], ['선택 안 함 · off', '선택 · on'], '라디오버튼'
    else:
        sizes, cols, txt = ['large', 'medium', 'small'], ['선택 안 함 · off', '선택 · on', '일부 선택 · indeterminate'], '체크박스'
    body = ''
    for s in sizes:
        rows = [(f'<strong>{n}</strong>', [check(kind, s, on, dis, txt) for on in range(len(cols))])
                for n, dis in [('기본 · default', 0), ('비활성 · disabled', 1)]]
        body += size_tit(f'Size={s}') + grid(len(cols), ['State'] + cols, rows, first='16rem') + code_block(check_code(kind, s), CHECK_NOTE[kind], f'Size={s} 코드 보기')
    return body

CHECK_NOTE = {
    'radio': '같은 묶음은 name을 같게 둔다. 선택 → checked · 비활성 → disabled. 설명 글(.krds-form-check-cnt)이 없으면 그 줄을 지운다. id · for · name은 화면마다 겹치지 않게 바꾼다.',
    'checkbox': '선택 → checked · 비활성 → disabled · 일부 선택 → 스크립트로 input.indeterminate = true. 설명 글(.krds-form-check-cnt)이 없으면 그 줄을 지운다. id · for는 화면마다 겹치지 않게 바꾼다.',
}

def check_code(kind, size):
    if kind == 'radio':
        items = ''.join(f'''
  <div class="krds-form-check {size}">
    <input type="radio" id="radio-0{k}" name="radio-group-01"{" checked" if k == 1 else ""}>
    <label for="radio-0{k}">라디오버튼</label>
    <div class="krds-form-check-cnt"><p class="krds-form-check-p">부가적인 설명이 들어갑니다.</p></div>
  </div>''' for k in (1, 2))
        return f'<div class="krds-check-area" role="radiogroup" aria-label="묶음 이름">{items}\n</div>'
    return f'''<div class="krds-form-check {size}">
  <input type="checkbox" id="check-01">
  <label for="check-01">체크박스</label>
  <div class="krds-form-check-cnt"><p class="krds-form-check-p">부가적인 설명이 들어갑니다.</p></div>
</div>'''

# ---------------------------------------------------------------- 14 탭
def type_tab(selected=0, only=None):
    items = ''
    for k, (t, n, _) in enumerate(TYPES):
        if only is not None and k != 0:
            continue
        sel = 'true' if k == selected else 'false'
        items += f'<button type="button" role="tab" class="cm-type-tab-item" aria-selected="{sel}">{type_badge(t)}{n}</button>'
    return f'<div class="cm-type-tab" role="tablist" aria-label="흥미 유형">{items}</div>'

TAB_NOTE = ('선택된 탭은 aria-selected="true"로 표시한다(디자인도 이 값을 따른다). 탭마다 aria-controls에 내용 영역 id를 적고, '
            '내용 영역은 role="tabpanel" · aria-labelledby로 탭과 잇는다. 탭을 바꾸는 스크립트는 공통 JS에 없어 화면에서 붙인다.')

def tab_code(wrap_open, wrap_close, items, item, panel_prefix, indent='  '):
    """탭 코드 : items = [(이름html, 선택 여부)]"""
    lines = [wrap_open]
    for k, (name, on) in enumerate(items, 1):
        lines.append(indent + item.format(sel='true' if on else 'false', act=' class="active"' if on else '', tab=f'{panel_prefix}-tab-{k}', panel=f'{panel_prefix}-panel-{k}', name=name))
    lines.append(wrap_close)
    panels = '\n'.join(f'<div id="{panel_prefix}-panel-{k}" role="tabpanel" aria-labelledby="{panel_prefix}-tab-{k}"{"" if on else " hidden"}>…</div>'
                       for k, (_, on) in enumerate(items, 1))
    return '\n'.join(lines) + '\n\n<!-- 탭 내용 -->\n' + panels

def tab_body():
    one = lambda sel: (f'<div class="sg-tab-one"><span class="sg-grid-th">상태={"선택" if sel else "기본"}</span>'
                       f'<div class="cm-type-tab" role="tablist" aria-label="흥미 유형 (상태 견본)">'
                       f'<button type="button" role="tab" class="cm-type-tab-item" aria-selected="{"true" if sel else "false"}">{type_badge("r")}현실형</button></div></div>')
    type_code = tab_code('<div class="cm-type-tab" role="tablist" aria-label="흥미 유형">', '</div>',
                         [(f'<img class="cm-type-badge" src="{P}/kr/img/type/badge-{t}.png" alt="">{n}', k == 0) for k, (t, n, _) in enumerate(TYPES)],
                         '<button type="button" role="tab" class="cm-type-tab-item" id="{tab}" aria-controls="{panel}" aria-selected="{sel}">{name}</button>', 'type')
    b = sub('유형 탭 (프로젝트 컴포넌트)', '흥미 유형을 고르는 탭이다. 흥미 유형별 직업 화면에서 여섯 개를 나란히 놓아 쓴다. 상태는 기본과 선택 두 가지이고, 이름 글자와 배지의 유형을 바꿔 쓴다.',
            '<div class="sg-box sg-box--img"><span class="sg-grid-th">화면에서 쓰는 모습 (1440px, 탭 사이는 테두리가 겹치게 -1px)</span>'
            f'<div class="sg-w1440">{type_tab(0)}</div></div>'
            f'<div class="sg-box sg-box--img sg-row">{one(0)}{one(1)}</div>'
            + code_block(type_code, '배지 그림은 badge-{r · i · a · s · e · c}.png 중 유형에 맞게 바꾼다. 배지는 꾸밈이라 alt를 비운다. ' + TAB_NOTE))
    tw = ['학교 소개', '개설 학과 <span class="sg-tab-num">5</span>', '학교 둘러보기', '홍보영상', '입학 정보']
    lis = ''.join(f'<li{ACTIVE_CLS if k == 0 else ""} role="presentation"><button type="button" class="btn-tab" role="tab" aria-selected="{"true" if k == 0 else "false"}">{t}</button></li>' for k, t in enumerate(tw))
    line_code = tab_code('<div class="krds-tab-area">\n  <div class="tab line">\n    <ul role="tablist" aria-label="학교 정보">', '    </ul>\n  </div>\n</div>',
                         [(re.sub(r'<span class="sg-tab-num">(\d+)</span>', r'\1', t), k == 0) for k, t in enumerate(tw)],
                         '<li{act} role="presentation"><button type="button" class="btn-tab" role="tab" id="{tab}" aria-controls="{panel}" aria-selected="{sel}">{name}</button></li>', 'school', '      ')
    b += sub('라인 탭', '', f'<div class="sg-box sg-box--img"><div class="krds-tab-area sg-tab-wrap"><div class="tab line"><ul role="tablist" aria-label="학교 정보">{lis}</ul></div></div></div>'
             + code_block(line_code, 'KRDS 라인 탭(krds-tab-area > tab line)이다. 선택된 탭의 li에 active를 함께 붙인다. ' + TAB_NOTE))
    pill = lambda sel: (f'<div class="sg-tab-one"><span class="sg-grid-th">상태={"선택" if sel else "기본"}</span>'
                        f'<div class="cm-pill-tab" role="tablist" aria-label="학교 상세 (상태 견본)"><button type="button" role="tab" class="cm-pill-tab-item" aria-selected="{"true" if sel else "false"}">탭 이름</button></div></div>')
    pill_code = tab_code('<div class="cm-pill-tab" role="tablist" aria-label="학교 상세">', '</div>', [('탭 이름', True), ('탭 이름', False), ('탭 이름', False)],
                         '<button type="button" role="tab" class="cm-pill-tab-item" id="{tab}" aria-controls="{panel}" aria-selected="{sel}">{name}</button>', 'detail')
    b += sub('학교 상세 / 탭', '변형 2가지', f'<div class="sg-box sg-box--img sg-row sg-row--top">{pill(0)}{pill(1)}</div>' + code_block(pill_code, TAB_NOTE))
    line = lambda sel: (f'<div class="sg-tab-one"><span class="sg-grid-th">상태={"선택" if sel else "기본"}</span>'
                        f'<div class="cm-line-tab" role="tablist" aria-label="학교 보기 (상태 견본)"><button type="button" role="tab" class="cm-line-tab-item" aria-selected="{"true" if sel else "false"}">탭 이름</button></div></div>')
    ltab_code = tab_code('<div class="cm-line-tab" role="tablist" aria-label="학교 보기">', '</div>', [('탭 이름', True), ('탭 이름', False), ('탭 이름', False)],
                         '<button type="button" role="tab" class="cm-line-tab-item" id="{tab}" aria-controls="{panel}" aria-selected="{sel}">{name}</button>', 'view')
    b += sub('학교 보기 / 본문 탭', '변형 2가지', f'<div class="sg-box sg-box--img sg-row sg-row--top">{line(0)}{line(1)}</div>' + code_block(ltab_code, TAB_NOTE))
    return b

# ---------------------------------------------------------------- 15 헤더 · 16 푸터 · 17 페이지 타이틀
INC = lambda name: f'<script src="{P}/kr/tmpl/include.js" data-inc="{name}"></script>'

def header_body():
    b = sub('메인 화면', '메인 화면 위에 겹쳐 놓는다. 글자가 흰색이라 어두운 바탕 위에 놓아 보였다.',
            f'<div class="sg-holder sg-holder--dark sg-holder--header cm-is-main">{INC("header")}</div>')
    b += sub('서브 화면', '서브 화면에 쓴다. 2차 메뉴가 함께 있다. 네 화면 모두 이 변형을 쓴다.',
             f'<div class="sg-holder">{INC("header")}</div>')
    return b

def footer_body():
    b = sub('메인 화면', '', f'<div class="sg-holder cm-is-main">{INC("footer")}</div>')
    b += sub('서브 화면', '네 화면 모두 이 변형을 쓴다.', f'<div class="sg-holder">{INC("footer")}</div>')
    return b

def crumb(a, b_):
    return (f'<div class="cm-page-top-util"><nav class="krds-breadcrumb-wrap" aria-label="현재 경로"><ol class="breadcrumb">'
            f'<li class="home"><a href="javascript:void(0);" class="txt">홈</a></li><li><a href="javascript:void(0);" class="txt">{a}</a></li>'
            f'<li><a href="javascript:void(0);" class="txt" aria-current="page">{b_}</a></li></ol></nav></div>')

STEPS = ('<ol class="cm-page-step"><li>STEP 01 기본 정보 입력</li><li>STEP 02 문항 응답</li>'
         '<li aria-current="step">STEP 03 결과 확인</li></ol>')

def acts(white):
    t = 'tertiary white' if white else 'tertiary navy'
    p = 'primary white' if white else 'primary'
    return (f'<div class="cm-page-title-actions">'
            f'<button type="button" class="krds-btn {t} medium"><i class="svg-icon ico-copy" aria-hidden="true"></i>링크 복사</button>'
            f'<button type="button" class="krds-btn {t} medium">이미지</button>'
            f'<button type="button" class="krds-btn {t} medium">PDF</button>'
            f'<button type="button" class="krds-btn {p} medium">QR 보기</button></div>')

def pagetitle_body():
    emph = (f'<div class="cm-page-top cm-page-top--emphasis"><div class="inner">{crumb("진로 진단", "학생 진단")}'
            f'<div class="cm-page-title"><h1 class="h-tit">학생 진단<span class="h-tit-sub">결과지</span></h1>{STEPS}{acts(1)}</div></div></div>')
    h360 = (f'<div class="cm-page-top cm-page-top--emphasis cm-page-top--h360"><div class="inner">{crumb("직업 알아보기", "흥미 유형별 직업")}'
            f'<div class="cm-page-title"><h1 class="h-tit">흥미 유형별 직업</h1>'
            f'<p class="desc">홀랜드 흥미 유형(RIASEC) 6가지에 따라 관련 직업을 안내합니다. 유형을 선택하면 해당 유형의 특징과 직업 목록을 볼 수 있습니다.</p></div>'
            f'<div class="cm-page-top-cnt">{type_tab(0)}</div></div></div>')
    hidden = (f'<div class="cm-page-top cm-page-top--emphasis cm-page-top--h360 cm-page-top--title-hidden" style="--page-top-img:none">'
              f'<div class="inner">{crumb("직업 알아보기", "직업 소개")}'
              f'<div class="cm-page-title"><h1 class="h-tit">직업 소개</h1></div>'
              f'<div class="cm-page-top-cnt sg-job-intro"><div class="sg-job-intro-txt">'
              f'<p class="sg-job-intro-tit">충남 직업계고에서<br>배울 수 있는 직업 <em>48개</em></p>'
              f'<p class="sg-job-intro-desc">직업 카드를 누르면 하는 일, 필요 역량, 전망과 연계 직업계고를 볼 수 있습니다.</p>'
              f'<p class="cm-guide-link">내 흥미 유형을 아직 모른다면? <a href="javascript:void(0);">학생 진단 해 보기</a></p></div>'
              f'<img class="sg-job-intro-hero" src="{P}/kr/img/job/hero.png" alt="" width="880" height="304"></div></div></div>')
    basic = (f'<div class="cm-page-top cm-page-top--basic"><div class="inner">{crumb("진로 진단", "학생 진단")}'
             f'<div class="cm-page-title"><h1 class="h-tit">학생 진단<span class="h-tit-sub">결과지</span></h1>{STEPS}{acts(0)}</div></div></div>')
    b = sub('강조형', '결과지와 핵심 목록 화면에 쓴다. 네 화면에서 3곳(높이 520 한 곳, 360 두 곳).', f'<div class="sg-holder">{emph}</div>')
    b += sub('강조형 · 사이즈 360', '높이를 360으로 줄이고 버튼과 단계를 끈 모습이다. 아래쪽에 유형 탭을 겹쳐 놓는다. 흥미 유형별 직업 화면에서 쓴다.', f'<div class="sg-holder">{h360}</div>')
    b += sub('강조형 · 사이즈 360 · 페이지 타이틀 없음', '높이를 360으로 줄이고 제목 줄을 끈 모습이다. 그 자리에 소개 영역을 올려놓는다. 직업 목록 화면에서 쓴다.', f'<div class="sg-holder">{hidden}</div>')
    b += sub('기본형', '게시판과 일반 화면에 쓴다. 네 화면에서 1곳.', f'<div class="sg-holder sg-holder--line">{basic}</div>')
    return b

# ---------------------------------------------------------------- 18 유형 배지 · 19 직업 캐릭터 · 20 배지
def typebadge_body():
    comp = ''.join(f'<figure>{type_badge(t, "70")}<figcaption>{n} {c}</figcaption></figure>' for t, n, c in TYPES)
    b = sub('컴포넌트', '유형 속성으로 여섯 가지를 바꿔 쓴다.', f'<div class="sg-box sg-box--img sg-figs">{comp}</div>')
    sizes = [('112', 1), ('70', 2), ('52', 6), ('30', 1), ('24', 6), ('22', 15)]
    rows = ''
    for px, u in sizes:
        mod = '' if px == '52' else px
        rows += (f'<div class="sg-size-row"><p class="sg-size-cap"><strong>{px}px</strong><span class="sg-use">사용 {u}곳</span></p>'
                 f'<div class="sg-row">' + ''.join(type_badge(t, mod) for t, _, _ in TYPES) + '</div></div>')
    b += sub('사용한 크기', '여섯 가지 크기로 쓴다. 가장 많이 쓰는 크기는 22px이다.', f'<div class="sg-box sg-box--img">{rows}</div>')
    return b

JOBS = [('r01', 'R01 쉐프'), ('r02', 'R02 로봇공학자'), ('r03', 'R03 신재생에너지 발전 기술자'), ('r04', 'R04 바이오필릭 디자이너'),
        ('r05', 'R05 사이버범죄수사관'), ('r06', 'R06 BIM 전문가 (건축정보모델링)'), ('r07', 'R07 메카트로닉스 기술자'), ('r08', 'R08 스마트팜 운영자'),
        ('i01', 'I01 인공지능 개발자'), ('i02', 'I02 바이오 인포매틱스'), ('i03', 'I03 AI 윤리 연구원'), ('i04', 'I04 휴머노이드 AI 개발자')]

def job_body():
    figs = ''.join(f'<figure><img class="cm-job-char" src="{P}/kr/img/job/{k}.png" alt=""><figcaption>{E(n)}</figcaption></figure>' for k, n in JOBS)
    b = sub('사용한 캐릭터', '현실형(R) 8종과 탐구형(I) 4종이다.', f'<div class="sg-box sg-box--img sg-jobs">{figs}</div>')
    b += sub('사용한 크기', '184px과 88px 두 가지 크기로 쓴다.',
             f'<div class="sg-box sg-box--img sg-row sg-row--bottom">'
             f'<figure><img class="cm-job-char cm-job-char--184" src="{P}/kr/img/job/r01.png" alt=""><figcaption>184px</figcaption></figure>'
             f'<figure><img class="cm-job-char" src="{P}/kr/img/job/r01.png" alt=""><figcaption>88px</figcaption></figure></div>')
    return b

BCOL = [('primary', 'primary'), ('secondary', 'secondary'), ('tertiary', 'gray'), ('point', 'point'),
        ('danger', 'danger'), ('warning', 'warning'), ('success', 'success'), ('info', 'information')]

def badge(pref, col, size):
    sz = '' if size == 'medium' else f' {size}'
    return f'<span class="krds-badge {pref}-{col}{sz}">Label</span>'

def badge_body():
    b = ''
    H = ['Size'] + [c for c, _ in BCOL]
    for typ, pref, d in [('outline', 'outline', '테두리만 있는 배지다.'), ('solid', 'bg', '색을 채운 배지다.'),
                         ('solid-pastel', 'bg-light', '옅은 색을 채운 배지다. 네 화면에서는 success · large를 쓴다.')]:
        rows = [(f'<strong>{s}</strong>', [badge(pref, k, s) for _, k in BCOL]) for s in ['large', 'medium', 'small']]
        code = '\n'.join(f'<span class="krds-badge {pref}-{k} large">Label</span>  <!-- {n} -->' for n, k in BCOL)
        b += sub(f'배지 (badge · Type={typ})', d, grid(8, H, rows, first='12rem')
                 + code_block(code, f'클래스 = krds-badge + {pref}-색 + 크기(large · 없음 = medium · small). '
                              '색 이름 : primary · secondary · gray(tertiary) · point · danger · warning · success · information(info).'))
    rows = [(f'<strong>{s}</strong>', [badge(p, 'disabled', s) for p in ['outline', 'bg', 'bg-light']]) for s in ['large', 'medium', 'small']]
    b += sub('비활성 (State=disabled)', '비활성 상태는 유형과 사이즈별로 한 가지씩 있다.', grid(3, ['Size', 'outline', 'solid', 'solid-pastel'], rows, first='12rem')
             + code_block('<span class="krds-badge outline-disabled large">Label</span>  <!-- outline -->\n'
                          '<span class="krds-badge bg-disabled large">Label</span>  <!-- solid -->\n'
                          '<span class="krds-badge bg-light-disabled large">Label</span>  <!-- solid-pastel -->',
                          '색 이름 자리에 disabled를 쓴다. 크기는 large · 없음(medium) · small.'))
    dot = lambda col, t: f'<figure><span class="krds-badge dot bg-{col}"><span class="sr-only">새 소식</span></span><figcaption>Type={t}</figcaption></figure>'
    b += sub('점 배지 (badge__dot)', '새 소식이 있음을 점으로 알린다.', f'<div class="sg-box sg-box--img sg-figs sg-figs--small">{dot("primary", "primary")}{dot("danger", "new")}</div>'
             + code_block('<span class="krds-badge dot bg-primary"><span class="sr-only">새 소식</span></span>  <!-- Type=primary -->\n'
                          '<span class="krds-badge dot bg-danger"><span class="sr-only">새 소식</span></span>  <!-- Type=new -->',
                          '점만으로는 뜻이 전해지지 않으므로 sr-only 글자를 넣는다.'))
    num = lambda col, n, t: f'<figure><span class="krds-badge number bg-{col}">{n}</span><figcaption>{t}</figcaption></figure>'
    b += sub('숫자 배지 (badge__number)', '개수를 숫자로 알린다.',
             f'<div class="sg-box sg-box--img sg-figs sg-figs--small">{num("primary", "5", "Type=primary, Number=0-9")}{num("primary", "+999", "Type=primary, Number=10-999")}'
             f'{num("danger", "5", "Type=new, Number=0-9")}{num("danger", "+999", "Type=new, Number=10-999")}</div>'
             + code_block('<span class="krds-badge number bg-primary">5<span class="sr-only">건</span></span>  <!-- Type=primary -->\n'
                          '<span class="krds-badge number bg-danger">+999<span class="sr-only">건</span></span>  <!-- Type=new -->',
                          '숫자 뒤 단위(건 · 개 등)를 sr-only 글자로 넣어 화면낭독기가 뜻을 읽게 한다. 999를 넘으면 +999로 쓴다.'))
    return b


# ---------------------------------------------------------------- 21 프로젝트 에셋(Figma) · 22~24 레이아웃에서 빼낸 것(Figma 밖)
def onbox(inner, dark=False):
    return f'<div class="sg-box sg-box--img{" sg-box--primary" if dark else ""}">{inner}</div>'

STEP_HTML = ('<ol class="cm-page-step{m}">\n  <li>STEP 01 기본 정보 입력</li>\n  <li>STEP 02 문항 응답</li>\n'
             '  <li aria-current="step">STEP 03 결과 확인</li>\n</ol>')

def step_body():
    b = sub('흰 바탕', '기본형 페이지 타이틀과 본문 위에서 쓴다. 지금 단계는 aria-current="step"으로 표시하고 굵게 보인다.',
            onbox(STEP_HTML.format(m='')) + code_block(STEP_HTML.format(m=''),
            '단계 수와 글자는 화면에 맞게 바꾼다. 지금 단계 li에만 aria-current="step"을 둔다.'))
    b += sub('어두운 바탕', '강조형 페이지 타이틀처럼 파란 바탕 위에서 쓴다. 강조형 페이지 타이틀 안에서는 저절로 흰 글자가 되고, 그 밖에서는 cm-page-step--inverse를 붙인다.',
             onbox(STEP_HTML.format(m=' cm-page-step--inverse'), True) + code_block(STEP_HTML.format(m=' cm-page-step--inverse'),
             '어두운 바탕 위에서만 cm-page-step--inverse를 붙인다.'))
    return b

GUIDE_HTML = '<p class="cm-guide-link{m}">내 흥미 유형을 아직 모른다면? <a href="javascript:void(0);">학생 진단 해 보기</a></p>'

def guide_body():
    b = sub('파란 바탕 위', '직업 목록 페이지 타이틀에서 쓴다. 흰 상자 안에 짧은 안내와 굵은 파란 링크를 둔다.',
            onbox(GUIDE_HTML.format(m=''), True) + code_block(GUIDE_HTML.format(m=''),
            '안내 글은 한 줄로 짧게 쓰고, 링크 글자는 갈 곳을 알 수 있게 쓴다(예: 학생 진단 해 보기). href는 주소가 정해지면 바꾼다.'))
    b += sub('흰 바탕 위', '흰 바탕 화면(직업 상세 · 결과 없음 등)에서는 테두리가 있는 cm-guide-link--line을 쓴다.',
             onbox(GUIDE_HTML.format(m=' cm-guide-link--line')) + code_block(GUIDE_HTML.format(m=' cm-guide-link--line'),
             '바탕이 흰색일 때만 cm-guide-link--line을 붙인다.'))
    return b

LOGO_HTML = ('<h1 class="cm-logo{m}">\n  <a href="javascript:void(0);">\n'
             '    <svg class="cm-logo-emblem" viewBox="0 0 35 35" fill="none" aria-hidden="true" focusable="false"><path d="M2 17.2346H32.4691M6.46191 6.46204L28.007 28.0071M17.2346 2V32.4691M28.007 6.46204L6.46191 28.0071" stroke="currentColor" stroke-width="4" stroke-linecap="round"/></svg>\n'
             '    <span class="cm-logo-txt"><em>AI</em>진로탐색 온라인서비스</span>\n  </a>\n</h1>')

EVENT_HTML = ('<div class="cm-event-link"{attr}>\n  <ul>\n'
              '    <li class="is-mbti"><a href="javascript:void(0);"><span class="cm-event-link-txt">MBTI로 진로 탐색하기</span><img src="/public-ui/themes/krds-career/pub/kr/img/common/ico-mbti.svg" alt=""></a></li>\n'
              '    <li class="is-tarot"><a href="javascript:void(0);"><span class="cm-event-link-txt">진로 행운 타로 바로가기</span><img src="/public-ui/themes/krds-career/pub/kr/img/common/ico-tarot.svg" alt=""></a></li>\n'
              '  </ul>\n</div>')

def holder_fig(inner, cap, dark=False, wide=False, plain=False, w=None):
    cls = 'sg-card' + (' sg-card--dark' if dark else '') + (' sg-card--wide' if wide else '') + (' sg-card--plain' if plain else '')
    st = f' style="width:{w}"' if w else ''
    return (f'<figure class="sg-fig{" sg-fig--wide" if wide else ""}"><div class="{cls}"{st}>{inner}</div>'
            f'<figcaption>{E(cap)}</figcaption></figure>')


JOB_ITEM = ('<li class="cm-job-item{cls}">\n'
  '  <div class="cm-job-item-row">\n'
  '    <span class="cm-job-item-thumb">{thumb}</span>\n'
  '    <div class="cm-job-item-info">\n'
  '      <strong class="cm-job-item-tit"><span class="cm-job-item-num">02</span>로봇공학자</strong>\n'
  '      <p class="cm-job-item-desc">기계와 로봇 시스템을 설계하고 제작하며 작동을 시험합니다.</p>\n'
  '    </div>\n'
  '    <div class="cm-job-item-dept">\n'
  '      <span class="cm-job-item-label">배울 수 있는 학과</span>\n'
  '      <p>기계과, 메카트로닉스과 외 5개</p>\n'
  '    </div>\n'
  '    <button type="button" class="krds-btn icon border small cm-job-item-toggle" aria-expanded="{exp}" aria-controls="{pid}"><i class="svg-icon ico-arrow-down" aria-hidden="true"></i><span class="sr-only">로봇공학자 {lab}</span></button>\n'
  '  </div>\n'
  '  <div class="cm-job-item-detail" id="{pid}"{hidden}>\n'
  '    <div class="cm-job-item-block">\n'
  '      <strong class="cm-job-item-subtit">하는 일</strong>\n'
  '      <ul class="cm-job-item-tasks">\n'
  '        <li>기계와 로봇 설계</li>\n        <li>제어 시스템과 소프트웨어 개발</li>\n        <li>시제품 제작과 테스트</li>\n'
  '      </ul>\n'
  '    </div>\n'
  '    <div class="cm-job-item-block">\n'
  '      <strong class="cm-job-item-subtit">배울 수 있는 학과 <em>7개</em></strong>\n'
  '      <div class="krds-tag-wrap medium">{tags}</div>\n'
  '    </div>\n'
  '    <div class="cm-job-item-btns">\n'
  '      <a href="javascript:void(0);" class="krds-btn primary medium">직업 자세히 보기<i class="svg-icon ico-arrow-right" aria-hidden="true"></i></a>\n'
  '      <a href="javascript:void(0);" class="krds-btn tertiary navy medium">이 직업 배우는 학교</a>\n'
  '    </div>\n'
  '  </div>\n'
  '</li>')
DEPTS = ['기계과', '메카트로닉스과', '미래자동차금형과', '미래자동차부품가공과', '스마트팩토리과', '정밀기계과', '철강로봇융합과']

def job_item(open_, pid, thumb=None):
    thumb = thumb or f'<img class="cm-job-char" src="{P}/kr/img/job/r02.png" alt="">'
    tags = ''.join(f'<span class="krds-btn-tag">{d}</span>' for d in DEPTS)
    return JOB_ITEM.format(cls=' is-open' if open_ else '', thumb=thumb, exp='true' if open_ else 'false', pid=pid,
                           lab='접기' if open_ else '펼치기', hidden='' if open_ else ' hidden', tags=tags)

NOIMG = [('모양=심볼', '<span class="cm-noimg cm-noimg--symbol"></span>'),
         ('모양=학생 아이콘', '<span class="cm-noimg"><i class="svg-icon ico-ph-student" aria-hidden="true"></i></span>'),
         ('모양=사람 아이콘', '<span class="cm-noimg"><i class="svg-icon ico-ph-user" aria-hidden="true"></i></span>'),
         ('모양=학사모 아이콘', '<span class="cm-noimg"><i class="svg-icon ico-ph-graduation-cap" aria-hidden="true"></i></span>'),
         ('모양=이미지 아이콘', '<span class="cm-noimg"><i class="svg-icon ico-ph-image" aria-hidden="true"></i></span>')]

SCHOOL = ('<a href="javascript:void(0);" class="cm-school-item{cls}">\n'
  '  <span class="cm-school-item-ico"><i class="svg-icon ico-ph-graduation-cap" aria-hidden="true"></i></span>\n'
  '  <span class="cm-school-item-txt">\n'
  '    <span class="cm-school-item-name">서산공업고등학교</span>\n'
  '    <span class="cm-school-item-meta"><strong>서산시</strong>정밀기계과</span>\n'
  '  </span>\n'
  '  <i class="svg-icon ico-arrow-right cm-school-item-arrow" aria-hidden="true"></i>\n'
  '</a>')

BANNER = ('<div class="cm-diag-banner{cls}">\n'
  '  <p class="cm-diag-banner-tit">나의 흥미 유형이 궁금하다면<br>진로 진단을 해 보세요.</p>\n'
  '  <a href="javascript:void(0);" class="krds-btn {btn} medium">학생 진단 바로가기<i class="svg-icon ico-arrow-right" aria-hidden="true"></i></a>\n'
  '</div>')

PAGE_BOTTOM = ('<div class="cm-page-bottom">\n'
  '  <p class="cm-page-bottom-txt">결과 링크는 24시간만 열립니다. 이미지·PDF로 저장해 두세요.</p>\n'
  '  <div class="cm-page-bottom-btns">\n'
  '    <a href="javascript:void(0);" class="krds-btn tertiary navy large">진단 이용 안내</a>\n'
  '    <a href="javascript:void(0);" class="krds-btn primary navy large">다시 진단하기</a>\n'
  '  </div>\n'
  '</div>')

JOB_CARD = ('<a href="javascript:void(0);" class="cm-job-card{cls}">\n'
  '  <span class="cm-job-card-img"><img class="cm-job-char cm-job-char--184" src="{P}/kr/img/job/r01.png" alt=""></span>\n'
  '  <span class="cm-job-card-body">\n'
  '    <span class="cm-job-card-main">\n'
  '      <span class="cm-job-card-type"><img class="cm-type-badge cm-type-badge--22" src="{P}/kr/img/type/badge-r.png" alt="">현실형</span>\n'
  '      <strong class="cm-job-card-name">쉐프</strong>\n'
  '      <span class="cm-job-card-phrase">내 손으로 직접 나만의 맛을 창조하는 자, Yes, Chef!!</span>\n'
  '    </span>\n'
  '    <span class="cm-job-card-dept"><span class="cm-job-item-label">배울 수 있는 학과</span>바이오식품과 · 식품가공과 외 1개</span>\n'
  '  </span>\n'
  '</a>')

def more_assets():
    b = sub('직업 목록 항목', '프로젝트 컴포넌트 「직업 목록 항목」이다. 흥미 유형별 직업 화면의 직업 목록 한 줄이다. 상태 속성으로 기본과 펼침 두 가지를 바꿔 쓴다. 번호 · 직업명 · 설명 · 학과는 속성으로 바꾸고, 썸네일은 캐릭터 속성으로 바꾼다. 이미지가 없으면 이미지 없음 속성을 켠다. 너비는 846이다.',
            '<div class="sg-box sg-box--img sg-figcol">'
            + holder_fig(f'<ul class="sg-plain">{job_item(False, "sg-job-a")}</ul>', '상태=기본', w='89.6rem')
            + holder_fig(f'<ul class="sg-plain">{job_item(True, "sg-job-b")}</ul>', '상태=펼침', w='89.6rem') + '</div>'
            + '<p class="sg-copy-hint">견본의 펼치기 단추를 누르면 실제로 열리고 닫힌다.</p>'
            + code_block(f'<ul class="cm-job-list">  <!-- 목록 틀은 화면에서 정함 -->\n' + job_item(False, 'job-02-detail') + '\n</ul>',
                         '펼치기 단추가 aria-expanded · 숨김 글자(펼치기 · 접기) · .is-open · 내용의 hidden을 함께 바꾼다(kr/js/common.js). aria-controls와 내용 id는 항목마다 다르게. '
                         '이미지가 없으면 썸네일 안에 &lt;span class="cm-noimg"&gt;&lt;i class="svg-icon ico-ph-user" aria-hidden="true"&gt;&lt;/i&gt;&lt;/span&gt;을 넣는다.'))
    b += sub('이미지 없음', '프로젝트 컴포넌트 「이미지 없음」이다. 이미지가 없을 때 쓰는 자리 표시다. 모양 속성으로 심볼 · 학생 아이콘 · 사람 아이콘 · 학사모 아이콘 · 이미지 아이콘 다섯 가지를 바꿔 쓴다. 직업 목록 항목은 사람 아이콘을 쓴다. 크기는 88 × 88이다.',
             '<div class="sg-box sg-box--img sg-box--line sg-figrow">' + ''.join(f'<figure class="sg-fig">{h}<figcaption>{c}</figcaption></figure>' for c, h in NOIMG) + '</div>'
             + code_block('\n'.join(f'{h}  <!-- {c} -->' for c, h in NOIMG), '모양은 안의 아이콘(ico-ph-student · user · graduation-cap · image)으로 바꾸고, 심볼은 cm-noimg--symbol을 붙인다. 꾸밈 자리 표시라 화면낭독기는 읽지 않는다.'))
    b += sub('학교 항목 · 박스형', '프로젝트 컴포넌트 「학교 항목 · 박스형」이다. 상태 속성으로 기본과 마우스 오버 두 가지를 바꿔 쓴다. 학교명 · 지역 · 학과는 속성으로 바꾼다. 크기는 358 × 71이다.',
             '<div class="sg-box sg-box--img sg-figrow">' + holder_fig(SCHOOL.format(cls=''), '상태=기본', plain=True, w='35.8rem') + holder_fig(SCHOOL.format(cls=' sg-hover'), '상태=마우스 오버', plain=True, w='35.8rem') + '</div>'
             + code_block(SCHOOL.format(cls=''), '마우스 오버 · 키보드 초점 모양은 저절로 바뀐다. 너비는 놓이는 자리(목록 칸)에 맞춰 늘어난다. href는 학교 상세 주소가 정해지면 바꾼다.'))
    b += sub('진단 유도 배너', '프로젝트 컴포넌트 「진단 유도 배너」이다. 학생 진단으로 바로 가는 안내 배너로, 여러 페이지에서 공통으로 쓴다. 색 속성으로 남색과 밝은 두 가지를 바꿔 쓴다. 밝은 색은 보조 안내용이다. 크기는 352 × 154이다.',
             '<div class="sg-box sg-box--img sg-figrow">' + holder_fig(BANNER.format(cls='', btn='primary white'), '색=남색', plain=True, w='35.2rem') + holder_fig(BANNER.format(cls=' cm-diag-banner--light', btn='primary'), '색=밝은', plain=True, w='35.2rem') + '</div>'
             + code_block('<!-- 색=남색 -->\n' + BANNER.format(cls='', btn='primary white') + '\n\n<!-- 색=밝은 -->\n' + BANNER.format(cls=' cm-diag-banner--light', btn='primary'),
                          '오른쪽 그림(kr/img/common/diag-banner.png)은 CSS가 붙이는 꾸밈 그림이다. 남색은 흰 버튼(primary white), 밝은 색은 파란 버튼(primary)을 쓴다.'))
    b += sub('Page Bottom', '프로젝트 컴포넌트 「Page Bottom」이다. 본문 아래에 놓는 안내문과 버튼이다. 본문에서 56 아래, 푸터에서 110 위에 놓는다. 안내문과 보조 버튼은 속성으로 켜고 끈다. 너비는 1440이다.',
             '<div class="sg-box sg-box--img">' + holder_fig(PAGE_BOTTOM.replace('class="cm-page-bottom"', 'class="cm-page-bottom sg-page-bottom"'), 'Page Bottom', wide=True) + '</div>'
             + code_block(PAGE_BOTTOM, '본문 맨 끝(content:end 바로 위)에 둔다. 위아래 간격(56 · 110)은 CSS가 맞춘다. 안내문이 없으면 p를, 보조 버튼이 없으면 첫 번째 버튼을 지운다.'))
    b += sub('직업 카드', '프로젝트 컴포넌트 「직업 카드」이다. 직업 목록 화면의 직업 카드다. 상태 속성으로 기본과 마우스 오버 두 가지를 바꿔 쓴다. 직업명 · 문구 · 학과 · 유형명과 캐릭터는 속성으로 바꾼다. 크기는 314 × 419이다.',
             '<div class="sg-box sg-box--img sg-box--line sg-figrow">' + holder_fig(JOB_CARD.format(cls='', P=P), '상태=기본', plain=True, w='31.4rem') + holder_fig(JOB_CARD.format(cls=' sg-hover', P=P), '상태=마우스 오버', plain=True, w='31.4rem') + '</div>'
             + code_block(JOB_CARD.format(cls='', P=P), '마우스 오버 · 키보드 초점 모양은 저절로 바뀐다. 캐릭터는 kr/img/job/, 유형 배지는 kr/img/type/badge-r · i · a · s · e · c 가운데 유형에 맞게 바꾼다(옆에 글자가 있으므로 alt=""). href는 직업 상세 주소가 정해지면 바꾼다.'))
    return b

def assets_body():
    disp = lambda m: LOGO_HTML.format(m=m).replace('<h1 ', '<p ').replace('</h1>', '</p>')
    b = sub('로고', '프로젝트 컴포넌트 「Logo / 가로형」이다. 색상 속성으로 컬러와 흰색 두 가지를 바꿔 쓴다. 컬러는 밝은 바탕, 흰색은 어두운 바탕 위에 놓는다. 크기는 279 × 34이다.',
            '<div class="sg-box sg-box--img sg-figrow">' + holder_fig(disp(''), '색상=컬러') + holder_fig(disp(' cm-logo--inverse'), '색상=흰색', True) + '</div>'
            + code_block('<!-- 색상=컬러 (밝은 바탕) -->\n' + LOGO_HTML.format(m='') + '\n\n<!-- 색상=흰색 (어두운 바탕) -->\n' + LOGO_HTML.format(m=' cm-logo--inverse'),
                         '헤더에서는 h1으로 쓰고, 헤더 밖(결과지 · 안내 화면)에서는 p 또는 div로 바꾼다. 메인 화면 헤더 안에서는 cm-logo--inverse 없이도 흰색이 된다. '
                         '엠블럼 그림 파일 : _common/resources/img/logo/emblem.svg (글자색으로 칠함). href는 주소가 정해지면 바꾼다.'))
    b += sub('이벤트 버튼 롤링', '프로젝트 컴포넌트 「이벤트버튼 롤링」이다. 헤더 2차 메뉴 오른쪽 끝에 놓는다. 마우스를 올리기 전에는 2.5초마다 MBTI 버튼과 타로 버튼을 번갈아 보여 준다. 크기는 167 × 23이다.',
             '<div class="sg-box sg-box--img sg-figrow">'
             + holder_fig(EVENT_HTML.format(attr=' data-roll="off" data-current="1"'), '상태=롤링 1 · MBTI')
             + holder_fig(EVENT_HTML.format(attr=' data-roll="off" data-current="2"'), '상태=롤링 2 · 타로') + '</div>'
             + '<p class="sg-copy-hint">견본에 마우스를 올리면 펼친 모습(두 버튼 나란히)을 볼 수 있다. 롤링은 헤더 구역 견본에서 움직인다.</p>'
             + code_block(EVENT_HTML.format(attr=''),
                          '롤링 · 펼침은 kr/js/common.js가 붙인다(2.5초마다 위로 0.4초). 마우스를 올리거나 키보드 초점이 들어오면 멈추고, 지금 버튼은 오른쪽 · 다른 버튼은 왼쪽에 구분선과 함께 나란히 펼친다. '
                          '움직임 줄이기 설정에서는 롤링하지 않는다. 글자는 그러데이션(MBTI #1392F4 → #8000FF, 타로 #822AFF → #1F55EA)이고, 아이콘은 옆 글자가 뜻을 전하므로 alt="".'))
    b += more_assets()
    return b

def illust_body():
    b = sub('페이지 타이틀 그림', '강조형 페이지 타이틀 오른쪽에 놓는 그림이다(408 × 430). 메뉴마다 다른 그림을 쓸 때는 --page-top-img 변수로 바꾼다.',
            onbox(f'<img class="sg-illust" src="{P}/kr/img/common/page-top-visual.png" alt="" width="408" height="430">', True)
            + code_block('<!-- 기본 그림 : 따로 쓰지 않아도 나옴 -->\n<div class="cm-page-top cm-page-top--emphasis"> … </div>\n\n'
                         '<!-- 메뉴별 그림으로 바꾸기 -->\n<div class="cm-page-top cm-page-top--emphasis" style="--page-top-img:url(/public-ui/themes/krds-career/pub/kr/img/common/page-top-visual.png)"> … </div>\n\n'
                         '<!-- 그림 없이 -->\n<div class="cm-page-top cm-page-top--emphasis" style="--page-top-img:none"> … </div>',
                         '파일 : kr/img/common/page-top-visual.png (2배 크기 816 × 860). 꾸밈 그림이라 화면낭독기는 읽지 않는다.'))
    b += sub('히어로 캐릭터', '직업 목록 페이지 타이틀 오른쪽에 놓는 캐릭터 4종(파티 디렉터 · 쉐프 · 화장품 연구원 · 119구급대원)이다(880 × 304).',
             onbox(f'<img class="sg-illust sg-illust--hero" src="{P}/kr/img/job/hero.png" alt="" width="880" height="304">', True)
             + code_block(f'<img src="{P}/kr/img/job/hero.png" alt="" width="880" height="304">',
                          '파일 : kr/img/job/hero.png (2배 크기 1760 × 608, 투명 바탕). 옆 글자가 내용을 전하므로 alt=""로 둔다.'))
    return b

# ---------------------------------------------------------------- 조립
HDR = json.load(open(os.path.join(DATA, 'sg_headers.json'))) + [
 ['Project assets (프로젝트 에셋)', '이 프로젝트에서만 쓰는 에셋이다. 로고, 헤더의 이벤트 버튼 롤링, 핵심디자인 페이지의 프로젝트 컴포넌트를 정리한다. 견본은 프로젝트 컴포넌트에 연결되어 있다.'],
 ['Page step (단계 표시)', '여러 단계를 거치는 화면에서 지금 어느 단계인지 알려 주는 표시다. 페이지 타이틀 안에서 쓰던 것을 따로 정리해, 페이지 타이틀 밖(본문 위 · 팝업)에서도 같은 모양으로 쓴다.'],
 ['Guide link (안내 링크 상자)', '다른 화면으로 이끄는 짧은 안내와 링크다. 직업 목록 페이지 타이틀에서 쓰던 것을 프로젝트 부품으로 만들었다.'],
 ['Illustration (그림)', '페이지 타이틀에 놓는 그림 파일이다. 강조형 배경 그림과 직업 목록 히어로 캐릭터를 정리한다.'],
]
SECS = [
 ('01', 'color', color_body, False), ('02', 'typography', typo_body, False), ('03', 'spacing', spacing_body, False),
 ('04', 'radius', radius_body, False), ('05', 'icon', icon_body, False), ('06', 'button', button_body, False),
 ('07', 'tag', tag_body, False), ('08', 'chip', chip_body, False),
 ('09', 'text-input', lambda: fields_body('input', '텍스트 입력 필드 (text_input)', '높이와 글자 크기는 같은 사이즈의 버튼과 같다. large 58 / 17, medium 46 / 15, small 40 / 15, xsmall 32 / 15. 모서리는 2px이다.', ['large', 'medium', 'small', 'xsmall'], {'medium': 1}), False),
 ('10', 'date-input', lambda: fields_body('date', '날짜 입력 필드 (date_input)', '높이와 글자 크기는 같은 사이즈의 버튼과 같다. large 58 / 17, medium 46 / 15, small 40 / 15. 모서리는 2px이다.', ['large', 'medium', 'small']), False),
 ('11', 'select', lambda: fields_body('select', '셀렉트 (selectbox)', '높이와 글자 크기는 같은 사이즈의 버튼과 같다. large 58 / 17, medium 46 / 15, small 40 / 15, xsmall 32 / 15. 모서리는 2px이다.', ['large', 'medium', 'small', 'xsmall']), False),
 ('12', 'radio', lambda: sub('라디오버튼 (radio_button)', '여러 항목 가운데 하나만 고를 때 쓴다. 사이즈는 large, medium 두 가지다.', check_body('radio')), False),
 ('13', 'checkbox', lambda: sub('체크박스 (checkbox)', '여러 항목을 고를 때 쓴다. 사이즈는 large, medium, small 세 가지다.', check_body('checkbox')), False),
 ('14', 'tab', tab_body, True), ('15', 'header', header_body, True), ('16', 'footer', footer_body, True),
 ('17', 'page-title', pagetitle_body, True), ('18', 'type-badge', typebadge_body, False),
 ('19', 'job-character', job_body, False), ('20', 'badge', badge_body, False),
 ('21', 'project-assets', assets_body, False), ('22', 'page-step', step_body, False),
 ('23', 'guide-link', guide_body, False), ('24', 'illustration', illust_body, False),
]

GROUP = {'01': 'foundation', '02': 'foundation', '03': 'foundation', '04': 'foundation', '05': 'icon',
         '08': 'form', '09': 'form', '10': 'form', '11': 'form', '12': 'form', '13': 'form',
         '06': 'component', '07': 'component', '20': 'component',
         '14': 'layout', '15': 'layout', '16': 'layout', '17': 'layout',
         '18': 'asset', '19': 'asset', '21': 'asset', '22': 'asset', '23': 'asset', '24': 'asset'}
TABS = [('all', '전체'), ('foundation', '기초'), ('icon', '아이콘'), ('form', '입력 · 선택'), ('component', '컴포넌트'),
        ('layout', '레이아웃'), ('asset', '프로젝트 에셋')]
body = ''
for num, slug, fn, wide in SECS:
    t, d = HDR[int(num)-1]
    body += sec(num, slug, t, d, fn(), wide, GROUP[num])
tab_li = ''.join(
    f'<li role="presentation"{ACTIVE_CLS if k == 0 else ""}><button type="button" class="btn-tab" role="tab" '
    f'id="sg-tab-{key}" data-sg-tab="{key}" aria-controls="sg-panel" aria-selected="{"true" if k == 0 else "false"}">{name}</button></li>'
    for k, (key, name) in enumerate(TABS))
# data-sg-tabs : 이 항목이 보이는 탭. 아이콘 탭에서는 구역 대신 그 안의 두 묶음을 보여 줌
SUB_TOC = {'icon': [('sg-icon-krds', '시스템 아이콘 (KRDS)'), ('sg-icon-ph', 'Phosphor 아이콘')]}
nav_items = ''
for num, slug, fn, wide in SECS:
    grp = GROUP[num]
    tabs = 'all' if grp in SUB_TOC else f'all {grp}'
    nav_items += f'<li data-sg-tabs="{tabs}"><a href="#sg-{slug}">{E(HDR[int(num)-1][0])}</a></li>'
for grp, items in SUB_TOC.items():
    nav_items += ''.join(f'<li data-sg-tabs="{grp}"><a href="#{i}">{E(t)}</a></li>' for i, t in items)
TABBAR = f'''
      <div class="sg-tabbar">
        <div class="krds-tab-area"><div class="tab line"><ul role="tablist" aria-label="스타일가이드 묶음">{tab_li}</ul></div></div>
        <nav class="sg-toc" aria-label="이 탭의 구역"><ul>{nav_items}</ul></nav>
      </div>'''
body = TABBAR + '\n      <div id="sg-panel" class="sg-panel" role="tabpanel" aria-labelledby="sg-tab-all">' + body + '\n      </div>'

page = f'''<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>프로젝트 스타일가이드 | AI진로탐색</title>
  <link rel="icon" href="data:,">
  <!-- 퍼블리싱 확인용 : 프로젝트 스타일가이드 (서버에 올리지 않음)
       기준 : Figma 「프로젝트 스타일가이드」 페이지 01 ~ 20 (같은 순서 · 같은 문구)
       - 견본은 실제 CSS(krds · krds-base · krds-custom · common.css)로 그립니다. 원본 CSS를 고치면 함께 바뀝니다.
       - 마우스 올림 · 누름 같은 상태는 styleguide.css 의 견본 전용 클래스(.sg-hover · .sg-pressed · .sg-focus …)로 고정해 보여 줍니다.
       - 헤더 · 푸터는 kr/tmpl 조각을 include.js 로 붙입니다(같은 조각을 두 번 붙여 id가 겹치는 것은 이 확인용 화면에서만 허용). -->

  <!-- ① KRDS -->
  <link rel="stylesheet" href="/vendor/krds/css/component/output.css">
  <!-- ② 공통 -->
  <link rel="stylesheet" href="{P}/_common/resources/css/krds-base.css">
  <!-- (서버) theme.css — 개발팀 -->
  <link rel="stylesheet" href="{P}/_common/resources/css/krds-custom.css">
  <!-- ③ 아이콘 -->
  <link rel="stylesheet" href="{P}/kr/css/icon.css">
  <!-- ④ 프로젝트 공통 컴포넌트 -->
  <link rel="stylesheet" href="{P}/kr/css/common.css">
  <!-- ⑤ 화면 전용 : 스타일가이드 -->
  <link rel="stylesheet" href="{P}/kr/css/styleguide.css">

  <script src="{P}/_common/resources/js/krds-display.js"></script>
</head>
<body class="sg-page">
  <div id="wrap">
    <main id="container" class="sg-wrap">
      <!-- content:start -->
      <h1 class="sr-only">프로젝트 스타일가이드</h1>
{body}
      <!-- content:end -->
    </main>
  </div>
  <script src="/vendor/krds/js/component/ui-script.js"></script>
  <script src="{P}/_common/resources/js/krds-custom.js"></script>
  <script src="{P}/_common/resources/js/krds-base.js"></script>
  <script src="{P}/kr/js/common.js"></script>
  <div class="sg-toast" role="status" aria-live="polite"></div>
  <script>
    /* 견본 전용 : 같은 조각을 여러 번 붙여 넣어 id가 겹치지 않게 — 견본 안의 건너뛰기 링크는 빼고, 헤더 · 푸터 id에는 번호를 붙임 */
    document.querySelectorAll('.sg-holder #krds-skip-link').forEach(function (el) {{ el.parentNode.removeChild(el); }});
    document.querySelectorAll('.sg-holder [id]').forEach(function (el, i) {{ el.id = el.id + '-sg' + (i + 1); }});

    /* 견본 전용 : 붙여 넣은 헤더 · 푸터의 링크도 빈 경로로 (건너뛰기 링크 같은 # 링크는 그대로) */
    document.querySelectorAll('.sg-holder a[href]').forEach(function (a) {{
      if (a.getAttribute('href').charAt(0) !== '#') {{
        a.setAttribute('href', 'javascript:void(0);');
        a.removeAttribute('target');
      }}
    }});

    /* 코드 복사 : data-sg-copy="코드" 또는 .sg-code 안의 pre */
    (function () {{
      var toast = document.querySelector('.sg-toast'), timer;
      function say(msg) {{
        toast.textContent = msg;
        toast.classList.add('is-show');
        clearTimeout(timer);
        timer = setTimeout(function () {{ toast.classList.remove('is-show'); }}, 1600);
      }}
      function copy(text) {{
        if (navigator.clipboard && window.isSecureContext) {{
          return navigator.clipboard.writeText(text);
        }}
        var ta = document.createElement('textarea');
        ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
        document.body.appendChild(ta); ta.select();
        try {{ document.execCommand('copy'); }} finally {{ document.body.removeChild(ta); }}
        return Promise.resolve();
      }}
      document.addEventListener('click', function (e) {{
        var btn = e.target.closest('[data-sg-copy], [data-sg-copy-target]');
        if (!btn) return;
        var text = btn.hasAttribute('data-sg-copy') ? btn.getAttribute('data-sg-copy')
          : btn.parentNode.querySelector('pre').textContent;
        copy(text).then(function () {{ say(btn.getAttribute('data-sg-msg') || '코드를 복사했습니다.'); }}, function () {{ say('복사하지 못했습니다. 코드를 직접 선택해 주세요.'); }});
      }});
    }})();

    /* 쓰임 변수 표 : 묶음 단추로 표를 바꾸고, 찾기 칸에 적으면 모든 묶음에서 찾습니다 */
    (function () {{
      var box = document.querySelector('.sg-var');
      if (!box) return;
      var tabs = [].slice.call(box.querySelectorAll('[data-sg-var-tab]'));
      var panels = [].slice.call(box.querySelectorAll('[data-sg-var-panel]'));
      var q = box.querySelector('#sg-var-q'), empty = box.querySelector('.sg-var-empty'), status = box.querySelector('.sg-var-status');
      var cur = tabs[0].getAttribute('data-sg-var-tab');
      function draw() {{
        var word = q.value.trim().toLowerCase(), hit = 0;
        tabs.forEach(function (t) {{ t.setAttribute('aria-pressed', !word && t.getAttribute('data-sg-var-tab') === cur ? 'true' : 'false'); }});
        panels.forEach(function (p) {{
          var n = 0;
          [].forEach.call(p.querySelectorAll('tbody tr'), function (tr) {{
            var ok = !word || tr.getAttribute('data-sg-var').toLowerCase().indexOf(word) > -1;
            tr.hidden = !ok; if (ok) n++;
          }});
          p.hidden = word ? n === 0 : p.getAttribute('data-sg-var-panel') !== cur;
          if (!p.hidden) hit += n;
        }});
        box.classList.toggle('is-searching', !!word);
        empty.hidden = hit > 0;
        status.textContent = word ? '찾은 변수 ' + hit + '개' : '';
      }}
      tabs.forEach(function (t) {{
        t.addEventListener('click', function () {{ cur = t.getAttribute('data-sg-var-tab'); q.value = ''; draw(); }});
      }});
      q.addEventListener('input', draw);
    }})();

    /* 견본 전용 : 체크박스 일부 선택(indeterminate)은 스크립트로만 켤 수 있습니다 */
    document.querySelectorAll('[data-sg-indeterminate]').forEach(function (el) {{ el.indeterminate = true; }});

    /* 묶음 탭 : 주소 끝(#form 등)에 탭을 남겨 새로고침 · 링크 공유 때 그 탭이 열립니다.
       #sg-구역이름 으로 들어오면 그 구역이 든 탭을 열고 구역으로 이동합니다. */
    (function () {{
      var tabs = [].slice.call(document.querySelectorAll('[data-sg-tab]'));
      var secs = [].slice.call(document.querySelectorAll('.sg-sec[data-sg-group]'));
      var toc = [].slice.call(document.querySelectorAll('.sg-toc li'));
      var panel = document.getElementById('sg-panel');
      var keys = tabs.map(function (t) {{ return t.getAttribute('data-sg-tab'); }});
      function show(key, keepHash) {{
        if (keys.indexOf(key) < 0) key = 'all';
        tabs.forEach(function (t) {{
          var on = t.getAttribute('data-sg-tab') === key;
          t.setAttribute('aria-selected', on ? 'true' : 'false');
          t.parentNode.classList.toggle('active', on);
          if (on) panel.setAttribute('aria-labelledby', t.id);
        }});
        secs.forEach(function (el) {{
          el.hidden = !(key === 'all' || el.getAttribute('data-sg-group') === key);
        }});
        toc.forEach(function (el) {{
          el.hidden = el.getAttribute('data-sg-tabs').split(' ').indexOf(key) < 0;
        }});
        if (!keepHash) history.replaceState(null, '', key === 'all' ? location.pathname : '#' + key);
        spy();
      }}
      /* 구역 목록 선택 상태 : 탭바 바로 아래에 걸친 구역을 선택으로 표시 */
      var links = [].slice.call(document.querySelectorAll('.sg-toc a'));
      var bar = document.querySelector('.sg-tabbar');
      function spy() {{
        var line = bar.getBoundingClientRect().bottom + 40, cur = null; /* 이동 위치(scroll-margin)보다 조금 아래까지 */
        var shown = links.filter(function (a) {{ return !a.parentNode.hidden; }});
        shown.forEach(function (a) {{
          var t = document.getElementById(a.getAttribute('href').slice(1));
          if (t && t.getBoundingClientRect().top <= line) cur = a;
        }});
        if (!cur) cur = shown[0];
        links.forEach(function (a) {{
          if (a === cur) a.setAttribute('aria-current', 'true');
          else a.removeAttribute('aria-current');
        }});
      }}
      window.addEventListener('scroll', spy, {{ passive: true }});
      tabs.forEach(function (t) {{
        t.addEventListener('click', function () {{
          show(t.getAttribute('data-sg-tab'));
          window.scrollTo(0, 0);
        }});
      }});
      function fromHash() {{
        var h = location.hash.slice(1);
        var sec = h && document.getElementById(h);
        if (sec && sec.classList.contains('sg-sec')) {{
          show(sec.getAttribute('data-sg-group'), true);
          sec.scrollIntoView();
        }} else {{
          show(h || 'all', true);
        }}
      }}
      /* 구역 목록 : 지금 탭을 그대로 두고 그 구역으로만 이동 */
      document.querySelectorAll('.sg-toc a').forEach(function (a) {{
        a.addEventListener('click', function (e) {{
          var sec = document.getElementById(a.getAttribute('href').slice(1));
          if (!sec) return;
          e.preventDefault();
          sec.scrollIntoView();
          var h = sec.querySelector('.sg-sec-tit, .sg-sub-tit');
          if (h) h.focus({{ preventScroll: true }});
        }});
      }});
      window.addEventListener('hashchange', fromHash);
      fromHash();
    }})();
  </script>
</body>
</html>
'''
os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
open(OUT_HTML, 'w').write(page)
print('html', len(page))

# ---------------------------------------------------------------- 상태 견본 CSS (원본의 :hover/:active/:focus 규칙을 복사)
def rules(css):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    out, i, depth, start, media = [], 0, 0, 0, None
    # 최상위 규칙만 (미디어쿼리 안은 건너뜀)
    pos = 0
    while True:
        m = re.search(r'[{}]', css[pos:])
        if not m:
            break
        j = pos + m.start()
        if css[j] == '{':
            if depth == 0:
                sel = css[start:j].strip()
                bstart = j + 1
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                if not sel.startswith('@'):
                    out.append((sel, css[bstart:j].strip()))
                start = j + 1
        pos = j + 1
    return out

src = open(ROOT + '/vendor/krds/css/component/output.css').read() + open(PUB + '/_common/resources/css/krds-custom.css').read() + open(PUB + '/kr/css/common.css').read()
gen = []
for sel, decl in rules(src):
    if '{' in decl:
        continue
    keep = []
    for s in sel.split(','):
        s = s.strip()
        if '[data-krds-mode' in s or not re.match(r'^(\.krds-btn|\.krds-tag-wrap|\.krds-form-select|\.cm-school-item|\.cm-job-card)', s):
            continue
        if ':hover' in s and ':focus' not in s and ':active' not in s:
            keep.append(s.replace(':hover', '.sg-hover'))
        elif ':active' in s and ':hover' not in s:
            keep.append(s.replace(':active', '.sg-pressed'))
        elif s.startswith('.krds-form-select') and ':focus' in s:
            keep.append(s.replace(':focus', '.sg-focus'))
    keep = [k for k in keep if ':disabled' not in k]
    if keep:
        gen.append(',\n'.join(keep) + ' {\n  ' + decl.replace('\n', '\n') + '\n}')
GEN = '\n'.join(gen)
base_css = open(os.path.join(HERE, 'styleguide_base.css')).read()
open(OUT_CSS, 'w').write(base_css + '\n/* ==========================================================================\n   견본 상태 고정 (자동 생성) — 원본 CSS의 :hover · :active · :focus 규칙을 그대로 복사해\n   .sg-hover · .sg-pressed · .sg-focus 클래스로 바꿨습니다. 원본 규칙이 바뀌면 다시 만듭니다.\n   ========================================================================== */\n' + GEN + '\n')
print('css rules', len(gen))
print('var check', VAR_CHECK)

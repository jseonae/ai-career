# -*- coding: utf-8 -*-
"""kr/css/icon.css 생성기 — 사용법은 같은 폴더 README.md"""
import re, glob, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))  # 저장소 맨 위
PUB = ROOT + '/public-ui/themes/krds-career/pub'
D = PUB + '/_common/resources/img/ico'
KRDS = set(re.findall(r'\.svg-icon\.ico-([a-z0-9_-]+)', open(ROOT + '/vendor/krds/css/component/output.css').read()))

def colors(f):
    s = re.sub(r'<clipPath.*?</clipPath>', '', open(f).read(), flags=re.S)
    return set(x.lower() for x in re.findall(r'(?:fill|stroke)="(#[0-9a-fA-F]{3,8}|white|black)"', s))

order = json.load(open(os.path.join(DATA, 'krds_order.json')))
ph = open(os.path.join(DATA, 'ph_order.txt')).read().strip().split(',')
mono, color, clash = [], [], []
for n in order:
    c = colors(f'{D}/krds/{n}.svg')
    (color if c != {'#213450'} else mono).append(n)
    if n in KRDS:
        clash.append(n)

def mask(cls, url):
    return (f'.svg-icon.{cls} {{\n  -webkit-mask: url("{url}") no-repeat center / contain;\n'
            f'  mask: url("{url}") no-repeat center / contain;\n}}')

def bg(cls, url):
    return (f'.svg-icon.{cls} {{\n  background: url("{url}") no-repeat center / contain;\n'
            f'  background-color: transparent !important;\n}}')

out = ['''@charset "UTF-8";
/* ==========================================================================
   프로젝트 아이콘 (.svg-icon.ico-*)
   - 기준 : Figma 「프로젝트 스타일가이드」 05 아이콘 (KRDS 시스템 아이콘 157 · Phosphor 103)
   - 쓰는 법 : KRDS와 같습니다.  <i class="svg-icon ico-search" aria-hidden="true"></i>
       · 크기는 KRDS .svg-icon 기본(24px). 바꿀 때는 width · height만 지정합니다.
       · 한 가지 색 아이콘은 글자색처럼 칠합니다(mask). 색은 background-color로 바꿉니다.
       · 여러 색 아이콘(국기 · 상태 아이콘 등)은 디자인 색 그대로 그립니다(아래 ② 구역).
       · 뜻을 전해야 하는 아이콘(글자 없이 아이콘만 있는 버튼 등)은 옆에 <span class="sr-only">설명</span>을 둡니다.
   - 이름 : KRDS 아이콘은 ico-{Figma 이름}, Phosphor 아이콘은 ico-ph-{이름} (_fill = 채운 모양)
   - 그림 : _common/resources/img/ico/krds/ · _common/resources/img/ico/ph/
   - KRDS output.css에 같은 이름이 있는 것(''' + ' · '.join(clash) + ''')은
     Figma 그림으로 덮어씁니다. KRDS 컴포넌트 안에서 쓰는 이 아이콘도 Figma 모양으로 바뀝니다.
   - 이 파일은 스타일가이드 작업 스크립트로 만듭니다. 아이콘을 더할 때는 그림을 폴더에 넣고 같은 형식으로 한 줄 추가합니다.
   ========================================================================== */

/* ① KRDS 시스템 아이콘 — 한 가지 색 (글자색으로 칠함) */''']
out += [mask(f'ico-{n}', f'../../_common/resources/img/ico/krds/{n}.svg') for n in mono]
out.append('\n/* ② KRDS 시스템 아이콘 — 여러 색 · 정해진 색 (그림 색 그대로) */')
out += [bg(f'ico-{n}', f'../../_common/resources/img/ico/krds/{n}.svg') for n in color]
out.append('\n/* ③ Phosphor 아이콘 — 한 가지 색 (글자색으로 칠함) */')
out += [mask(f'ico-{n}', f'../../_common/resources/img/ico/ph/{n}.svg') for n in ph]
open(PUB + '/kr/css/icon.css', 'w').write('\n'.join(out) + '\n')
json.dump({'color': color, 'clash': clash}, open(os.path.join(DATA, 'icon_meta.json'), 'w'))
print(len(mono), len(color), len(ph), clash)

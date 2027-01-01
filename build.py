#!/usr/bin/env python3
"""연구 홈페이지 생성기: content/ 의 Markdown 과 site.yml 을 읽어 _site/ 에 정적 HTML 을 만든다.

  python build.py build                                   # _site/ 만들기
  python build.py import-journal 개발일지.md --project QFFT [--since 2026-11-01] [--match 키워드]
  python build.py selftest                                # 스스로 점검
"""
import argparse
import datetime as dt
import hashlib
import html
import re
import shutil
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

import markdown
import yaml

ROOT = Path(__file__).resolve().parent
CSS_V = ''
VISIT_ARTICLE = 'experiments/2026-11-12-mf-g-inference-interventions.html'
STATUSES = ['계획', '진행 중', '완료', '실패', '보류']
IDEA, NOIDEA = '아이디어 후보', '아이디어 후보 제외'
NAV = [('home', 'index.html', '홈'), ('research', 'research/index.html', '연구'), ('experiments', 'experiments/index.html', '실험 기록'),
       ('concepts', 'concepts/index.html', '개념'),
       ('meetings', 'meetings/index.html', '회의기록'), ('talks', 'talks/index.html', '발표자료'), ('about', 'about.html', '소개')]
FRONT = re.compile(r'^---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)', re.S)
PART = re.compile(r'<!-- part: ([\w-]+) -->')


def esc(s):
    return html.escape(str(s if s is not None else ''), quote=True)


def md(text):
    return markdown.markdown(text or '', extensions=['tables', 'fenced_code', 'sane_lists'])


def as_date(v, fallback):
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})', str(v or fallback or ''))
    return dt.date(*map(int, m.groups())) if m else dt.date(1970, 1, 1)


def read_doc(p):
    text = p.read_text(encoding='utf-8')
    m = FRONT.match(text)
    meta = (yaml.safe_load(m.group(1)) or {}) if m else {}
    body = text[m.end():] if m else text
    meta['date'] = as_date(meta.get('date'), p.stem)
    meta['slug'] = p.stem
    meta['body'] = body if str(body).strip() else str(meta.get('body') or '')
    return meta


def load(root, kind):
    docs = [read_doc(p) for p in sorted((root / 'content' / kind).glob('*.md'))]
    return sorted([d for d in docs if d.get('published', True) is not False], key=lambda d: (d['date'], d['slug']), reverse=True)


def pill(status):
    i = STATUSES.index(status) if status in STATUSES else -1
    return f'<span class="pill s{i}">{esc(status)}</span>' if status else ''


def idea_mark(d):  # 머리말 idea: 후보(또는 true) → '1', idea: 제외 → 'x', 없으면 '0'
    v = d.get('idea')
    return '1' if v is True or v == '후보' else 'x' if v == '제외' else '0'


def idea_rank(d):
    rank = d.get('idea_rank')
    return rank if type(rank) is int and rank > 0 else None


def ranked_ideas(exps, project):
    candidates = (e for e in exps if project and e.get('project') == project and idea_mark(e) == '1')
    return sorted(candidates, key=lambda e: idea_rank(e) or float('inf'))


def priority_index(exps, project):
    """Use the same project-local tags for the overview and the methods report."""
    items = []
    for e in ranked_ideas(exps, project):
        rank = idea_rank(e)
        if not rank:
            continue
        title = e.get('method_name') or e.get('title') or e['slug']
        reason = esc(e.get('rank_reason') or e.get('summary'))
        items.append(f'<li><a href="../experiments/{quote(e["slug"])}.html">'
                     f'<strong>{rank}순위</strong> {esc(title)}</a><span>{reason}</span></li>')
    return '<ol class="qp-priorities">' + ''.join(items) + '</ol>' if items else ''


def idea_pill(d):  # 논문화 가능한 아이디어 후보와 가망 없어 뺀 것 표시
    m = idea_mark(d)
    return f'<span class="pill idea">{IDEA}</span>' if m == '1' else f'<span class="pill noidea">{NOIDEA}</span>' if m == 'x' else ''


def page(site, title, body, depth, active):
    r = '../' * depth
    links = []
    for key, href, label in NAV:
        cur = ' aria-current="page"' if key == active else ''
        links.append(f'<a href="{r}{href}"{cur}>{label}</a>')
    name = esc(site.get('name') or '연구 기록')
    full = name if active == 'home' else f'{esc(title)} · {name}'
    body = body.replace('="/uploads/', f'="{r}uploads/')  # 관리 화면이 넣는 /uploads/ 절대 경로를 저장소 이름 경로에서도 동작하게
    study = ''
    if active == 'concepts':
        study = (f'<link rel="stylesheet" href="{r}static/study.css?v={STUDY_V}">\n'
                 f'<script src="{r}static/study.js?v={STUDY_V}" defer></script>')
    return f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full}</title>
<meta name="description" content="{esc(site.get('tagline'))}">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
<link rel="stylesheet" href="{r}static/style.css?v={CSS_V}">{study}
</head>
<body>
<header class="top"><div class="inner"><a class="brand" href="{r}index.html">{name}</a><nav>{''.join(links)}</nav></div></header>
<main class="inner">
{body}
</main>
<footer class="inner"><span>{name}</span><span>마지막 갱신 {dt.date.today().isoformat()}</span></footer>
</body>
</html>
'''


def method_name(d):  # 머리말 method_name: 아이디어 후보의 방법에 붙인 이름. 목록의 제목 앞에 굵게 보인다
    return f'<strong>{esc(d["method_name"])}</strong>: ' if d.get('method_name') else ''


def method_examples(d, *, expanded=False):
    blocks = []
    fields = [('problem', '문제와 입력'), ('comparison', '비교 방법'), ('assessment', '판정')]
    for e in d.get('method_examples') or []:
        terms = ''.join(f'<dt>{label}</dt><dd>{esc(e[key])}</dd>' for key, label in fields)
        blocks.append(f'<details class="method-example"{" open" if expanded else ""}>'
                      f'<summary><span class="small">{esc(e["kind"])}</span> {esc(e["title"])}</summary>'
                      f'<dl>{terms}</dl></details>')
    return ''.join(blocks)


def support_list(sup, r):  # 머리말 supports: 방법 이름, supports_role: 역할. 그 방법(후보)의 근거 글이라 따로 순위를 매기지 않고 방법 아래에 묶어 보인다
    if not sup:
        return ''
    items = ''.join(f'<li>{esc(e.get("supports_role") or "근거")}: <a href="{r}experiments/{quote(e["slug"])}.html">{esc(e.get("title") or e["slug"])}</a></li>'
                    for e in sorted(sup, key=lambda e: (e['date'], e['slug'])))
    return f'<div class="method-example"><span class="small">이 방법의 근거 글 {len(sup)}편</span><ul class="small">{items}</ul></div>'


def exp_row(d, r, *, show_rank=False, sup=()):
    proj = f'<span class="proj">{esc(d.get("project"))}</span>' if d.get('project') else ''
    summ = f'<p>{esc(d.get("summary"))}</p>' if d.get('summary') else ''
    date = f'<time>{d["date"].isoformat()}</time>'
    if show_rank:
        rank = idea_rank(d)
        label = f'{rank}순위' if rank else '순위 검토 중'
        date = f'<span><strong>{label}</strong><br>{date}</span>'
    return (f'<li class="row" data-status="{esc(d.get("status"))}" data-project="{esc(d.get("project"))}" data-idea="{idea_mark(d)}">'
            f'{date}{pill(d.get("status"))}{idea_pill(d)}'
            f'<a class="title" href="{r}experiments/{quote(d["slug"])}.html">{method_name(d)}{esc(d.get("title") or d["slug"])}</a>{proj}{summ}'
            f'{method_examples(d) + support_list(sup, r) if show_rank else ""}</li>')


def event_row(d, r, section):
    ev = f'<span class="proj">{esc(d.get("event"))}</span>' if d.get('event') else ''
    summ = f'<p>{esc(d.get("summary"))}</p>' if d.get('summary') else ''
    return (f'<li class="row"><time>{d["date"].isoformat()}</time>'
            f'<a class="title" href="{r}{section}/{quote(d["slug"])}.html">{esc(d.get("title") or d["slug"])}</a>{ev}{summ}</li>')


def part_html(d):
    """머리말 part_of가 있는 연구 글. 카드를 따로 만들지 않고 그 연구 글의 <!-- part: 파일이름 --> 자리에 접어서 넣는다. 제목은 한 단계씩 내린다."""
    body = md(d['body'])
    for n in (5, 4, 3, 2):
        body = re.sub(rf'<(/?)h{n}\b', rf'<\g<1>h{n + 1}', body)
    return (f'<details class="qp-history qp-part" id="{esc(d["slug"])}">'
            f'<summary>{esc(d.get("part_label") or d.get("title") or d["slug"])}</summary>{body}</details>')


def moved(target, title, label, anchor=''):  # 옛 주소를 새 주소로 잇는다. 주소 뒤의 #절은 그대로 옮기고, 없으면 anchor로 보낸다
    where = f'(location.hash || "{anchor}")' if anchor else 'location.hash'
    return f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><title>{title}</title>
<link rel="canonical" href="{target}">
<script>location.replace("{target}" + location.search + {where});</script>
<meta http-equiv="refresh" content="0;url={target}{anchor}"></head>
<body><a href="{target}{anchor}">{label}</a></body></html>'''


# 접힌 부분 안의 절로 가는 링크를 누르거나 그 주소로 들어오면 접힌 곳을 펼치고 그 절로 옮긴다
OPEN_FOLD = '''<script>
(function(){function go(){var e=document.getElementById(decodeURIComponent(location.hash.slice(1))),o=0;
for(var p=e;p;p=p.parentElement)if(p.tagName==='DETAILS'&&!p.open){p.open=true;o=1;}if(o)e.scrollIntoView();}
addEventListener('hashchange',go);
document.addEventListener('click',function(v){if(v.target.closest&&v.target.closest('a[href^="#"]'))setTimeout(go,0);});go();})();
</script>'''


def research_card(d, exps, r):
    n = sum(1 for e in exps if d.get('project') and e.get('project') == d.get('project'))
    meta = ' · '.join(x for x in [pill(d.get('status')), f'실험 기록 {n}개' if n else ''] if x)
    summ = f'<p>{esc(d.get("summary"))}</p>' if d.get('summary') else ''
    return (f'<article class="card"><h3><a href="{r}research/{quote(d["slug"])}.html">{esc(d.get("title") or d["slug"])}</a></h3>'
            f'{summ}<p class="meta">{meta}</p></article>')


def talk_files(d, root):
    """발표 파일의 (원본 경로, PDF 경로)를 사이트 기준 상대 경로로 돌려준다. PDF가 없으면 None."""
    f = str(d.get('file') or '').lstrip('/')
    if not f:
        return None, None
    if f.lower().endswith('.pdf'):
        return f, f
    pdf = root / '_converted' / (Path(f).stem + '.pdf')  # ponytail: 하위 폴더에 같은 이름 파일이 있으면 겹침. 생기면 경로를 이름에 넣을 것
    return f, (f'uploads/pdf/{Path(f).stem}.pdf' if pdf.exists() else None)


def talk_attachment(d, root):
    orig, pdf = talk_files(d, root)
    orig, pdf = (quote(x, safe='/') if x else x for x in (orig, pdf))
    if pdf:
        viewer = (f'<div class="viewer"><object data="../{esc(pdf)}" type="application/pdf" aria-label="발표 슬라이드">'
                  f'<p>이 브라우저에서는 PDF를 바로 보여 줄 수 없습니다. <a href="../{esc(pdf)}">PDF 열기</a></p></object></div>')
        acts = f'<a class="btn" href="../{esc(pdf)}" target="_blank" rel="noopener">새 창에서 보기</a>'
    else:
        viewer = '<p class="empty">PDF 변환본이 아직 없습니다. 방금 올렸다면 몇 분 뒤 새로 고쳐 보세요.</p>' if orig else ''
        acts = ''
    if orig:
        acts += f'<a class="btn" href="../{esc(orig)}" download>원본 내려받기</a>'
    return viewer + (f'<div class="actions">{acts}</div>' if acts else '')


COURSES = {
    'cueunbind': ('CueUnbind', '긴 풀이 습관은 어떻게 바뀔까?',
                  '첫 단어와 지시문의 영향을 나눠서 헤드와 뉴런을 고르는 과정을 따라갑니다.',
                  [(0, '출발점과 모델 구조'), (4, '원인을 찾는 실험'), (5.2, '선정과 편집'), (7, '결과 읽기')]),
    'middleflow': ('Middleflow', '잠재 추론에는 몇 층이 필요할까?',
                   '오리알 문제 한 개로 잠재 벡터의 이동을 따라가고 정확도와 비용을 비교합니다.',
                   [(0, '한 문제로 보는 구조'), (4, '대조 실험과 결과 읽기')]),
}


def study_rows(docs, current=None, offset=0):
    rows = []
    for i, d in enumerate(docs, 1 + offset):
        slug = d['slug']
        title, question = esc(d.get('title') or slug), esc(d.get('question'))
        here = ' aria-current="page"' if current == slug else ''
        search = '' if current else f' data-terms="{esc(d.get("terms"))} {esc(d.get("summary"))}"'
        rows.append(f'<li{search}><a href="{quote(slug)}.html"{here}><span class="study-no">{i:02}</span>'
                    f'<span class="study-name">{title}</span><span class="study-question">{question}</span>'
                    '<span class="study-jump" aria-hidden="true">→</span></a></li>')
    return '<ol class="study-rows">' + ''.join(rows) + '</ol>'


def study_pages(concepts, site, write):
    decks = []
    sections = []
    for track, (name, topic, intro, groups) in COURSES.items():
        docs = [d for d in concepts if d.get('track', 'cueunbind') == track]
        if not docs:
            continue
        total = len(docs)
        decks.append(f'<a class="study-deck {track}" href="#{track}">'
                     f'<span class="study-label">{name}</span><span class="study-count">{total}편 ↓</span>'
                     f'<strong>{topic}</strong><span class="study-desc">{intro}</span></a>')
        blocks = []
        for j, (start, label) in enumerate(groups):
            stop = groups[j + 1][0] if j + 1 < len(groups) else float('inf')
            group = [d for d in docs if start <= d.get('order', 99) < stop]
            if group:
                blocks.append(f'<section class="study-block"><h3>{label}</h3>' + study_rows(group, offset=docs.index(group[0])) + '</section>')
        sections.append(f'<section class="study-track {track}" id="{track}"><div class="study-cap">'
                        f'<h2>{name}</h2><a href="#study-start">처음으로 ↑</a></div>' + ''.join(blocks) + '</section>')
        for i, d in enumerate(docs):
            title = d.get('title') or d['slug']
            toc = study_rows(docs, d['slug'])
            def neighbor(n, label):
                if 0 <= n < total:
                    t = docs[n]
                    return f'<a href="{quote(t["slug"])}.html"><small>{label}</small>{esc(t.get("title") or t["slug"])}</a>'
                return f'<a href="index.html#{track}"><small>전체 목차</small>{name}</a>'
            body = f'''<article id="study-start" class="study study-lesson {track}">
<div class="study-crumb"><a href="index.html">개념</a> / <a href="index.html#{track}">{name}</a> / <span>{i + 1:02} / {total:02}</span></div>
<details class="study-menu"><summary>{name} 목차</summary>{toc}</details>
<header><h1>{esc(title)}</h1><p class="study-prompt">{esc(d.get("question"))}</p><p class="study-answer">{esc(d.get("summary"))}</p></header>
<div class="prose">{md(d['body'])}</div>
<nav class="study-nav" aria-label="학습 순서">{neighbor(i - 1, "← 이전 글")}{neighbor(i + 1, "다음 글 →")}</nav>
<a class="study-up" href="#study-start">맨 위로 ↑</a></article>'''
            write(f'concepts/{d["slug"]}.html', page(site, title, body, 1, 'concepts'))
    body = f'''<div id="study-start" class="study study-home">
<header><h1>개념 공부</h1><p>처음이라면 각 과정의 01번부터, 막힌 부분이 있다면 질문을 골라 읽어 보세요.</p></header>
<div class="study-decks">{"".join(decks)}</div>
<div class="study-find" hidden><label for="study-search">개념 찾기</label>
<input id="study-search" type="search" placeholder="예: 0.73, 21층, CODI, KV 캐시" autocomplete="off">
<output for="study-search" aria-live="polite"></output></div>
{"".join(sections) or '<p class="empty">아직 올린 개념 설명이 없습니다.</p>'}</div>'''
    write('concepts/index.html', page(site, '개념 공부', body, 1, 'concepts'))



def visit_account(value):
    """Only a public site name, never an arbitrary tracking URL or a token."""
    code = str(value or '').strip().lower()
    if not code:
        return ''
    m = re.fullmatch(r'(?:https://)?([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)\.goatcounter\.com(?:/count)?/?', code)
    if not m or m[1] in {'www', 'static', 'api'}:
        raise ValueError('조회 통계 주소는 https://계정명.goatcounter.com 형식으로 입력하세요.')
    return m[1]


def visit_settings(site, account, all_pages, version):
    scope = ('이 사이트의 공개 HTML 페이지' if all_pages else
             f'<a href="{VISIT_ARTICLE}">추론 때 latent 바꾸기</a> 글')
    connection = ('현재 조회 통계 서비스가 연결되지 않아 이 사이트에서 조회를 전송하지 않습니다.'
                  if not account else
                  f'집계 대상은 {scope}입니다. '
                  f'<a href="https://{account}.goatcounter.com/" rel="noreferrer">운영자 통계 열기</a>')
    body = f'''<h1>조회 집계 설정</h1>
<p class="lead">{connection}</p>
<section class="visit-prefs" aria-labelledby="browser-title">
<h2 id="browser-title">내 방문 제외</h2>
<p id="visit-choice" role="status">이 브라우저의 설정을 확인하고 있습니다.</p>
<button type="button" disabled id="visit-toggle">이 브라우저의 조회 제외</button>
<noscript>자바스크립트가 꺼져 있으면 조회를 전송하지 않습니다.</noscript>
<p class="small">선택은 이 브라우저에만 저장됩니다. 다른 기기와 브라우저에도 각각 설정해 주세요.
사이트 데이터를 지우면 설정이 사라집니다.</p>
</section>
<section class="prose"><h2>어떤 정보가 집계되나요?</h2>
<p>통계 서비스가 연결되면 화면에 표시한 글의 공개 경로를 GoatCounter에 보냅니다.
검색어, 주소의 물음표 뒤 내용, 페이지 안의 위치와 이전 페이지 주소는 전송하지 않습니다.
브라우저가 보내는 기본 요청 정보의 처리는 <a rel="noreferrer" href="https://www.goatcounter.com/help/privacy">GoatCounter 개인정보 처리 안내</a>에서 확인할 수 있습니다.</p>
<p>이 설정 화면은 집계하지 않습니다. 브라우저에서 추적 방지 신호(DNT 또는 GPC)를 보내는 경우에도 조회를 제외합니다.</p>
</section>
<script defer src="static/visits.js?v={version}" data-settings="browser"></script>'''
    return page(site, '조회 집계 설정', body, 0, '').replace(
        '</head>', '<meta name="robots" content="noindex,nofollow">\n</head>', 1)


def build(root=ROOT, out=None):
    out = Path(out or root / '_site')
    site = yaml.safe_load((root / 'site.yml').read_text(encoding='utf-8')) or {}
    exps, talks = load(root, 'experiments'), load(root, 'talks')
    meetings = load(root, 'meetings')
    research = sorted(load(root, 'research'), key=lambda d: (d.get('order') or 99, d['slug']))
    parts = {d['slug']: d for d in research if d.get('part_of')}  # 다른 연구 글 안에 들어가는 글
    research = [d for d in research if not d.get('part_of')]
    concepts = sorted(load(root, 'concepts'), key=lambda d: (d.get('order', 99), d['slug']))
    for d in concepts:
        if d.get('track', 'cueunbind') not in COURSES:
            raise ValueError(f'개념 글의 track 확인 필요 {d["slug"]}')
    if out.exists():
        shutil.rmtree(out)
    (out / 'experiments').mkdir(parents=True)
    (out / 'talks').mkdir()
    (out / 'meetings').mkdir()
    (out / 'research').mkdir()
    (out / 'concepts').mkdir()
    global CSS_V, STUDY_V  # 스타일이 바뀌면 주소가 바뀌어 브라우저 캐시(GitHub Pages 10분)를 건너뛴다
    CSS_V = hashlib.md5((root / 'static' / 'style.css').read_bytes()).hexdigest()[:8]
    assets = [root / 'static' / f'study.{ext}' for ext in ('css', 'js')]
    STUDY_V = hashlib.sha256(b''.join(a.read_bytes() for a in assets if a.is_file())).hexdigest()[:10]
    shutil.copytree(root / 'static', out / 'static')
    if (root / 'uploads').exists():
        shutil.copytree(root / 'uploads', out / 'uploads', ignore=shutil.ignore_patterns('.gitkeep'))
    for pdf in (root / '_converted').glob('*.pdf'):
        (out / 'uploads' / 'pdf').mkdir(parents=True, exist_ok=True)
        shutil.copy2(pdf, out / 'uploads' / 'pdf' / pdf.name)

    account = visit_account(site.get('visits_url'))
    all_pages = site.get('visits_all') is True
    script = root / 'static' / 'visits.js'
    version = hashlib.sha256(script.read_bytes()).hexdigest()[:10]
    (out / 'visits.html').write_text(visit_settings(site, account, all_pages, version), encoding='utf-8')

    def write(rel, html_text):
        # The old talk redirect has no page footer. Count its destination only.
        if (all_pages or rel == VISIT_ARTICLE) and '<footer class="inner">' in html_text:
            prefix = '../' * rel.count('/')
            link = f'<a href="{prefix}visits.html">조회 집계 설정</a>'
            html_text = html_text.replace('</footer>', link + '</footer>', 1)
            if account:
                canonical = '/' if rel == 'index.html' else '/' + rel
                tag = (f'<script defer src="{prefix}static/visits.js?v={version}" '
                       f'data-account="{account}" data-page="{esc(canonical)}"></script>')
                html_text = html_text.replace('</head>', tag + '\n</head>', 1)
        (out / rel).write_text(html_text, encoding='utf-8')

    # 홈
    empty_e = '<p class="empty">아직 공개한 실험 기록이 없습니다.</p>'
    empty_m = '<p class="empty">아직 공개한 회의기록이 없습니다.</p>'
    empty_t = '<p class="empty">아직 올린 발표자료가 없습니다. 관리 화면의 "발표자료"에서 PPT를 올리면 여기에 나타납니다.</p>'
    links = ''.join(f'<li><a href="{esc(l.get("url"))}">{esc(l.get("label"))}</a></li>' for l in site.get('links') or [] if l.get('url'))
    home = f'''<section class="hero"><h1>{esc(site.get('name') or '연구 기록')}</h1>
<p class="tagline">{esc(site.get('tagline'))}</p><div class="prose">{md(site.get('intro'))}</div>{f'<ul class="links">{links}</ul>' if links else ''}</section>
{f'<section><div class="sec-head"><h2>연구</h2><a href="research/index.html">전체 보기</a></div><div class="cards">' + ''.join(research_card(d, exps, '') for d in research) + '</div></section>' if research else ''}
<div class="cols">
<section><div class="sec-head"><h2>최근 실험 기록</h2><a href="experiments/index.html">전체 보기</a></div>
{'<ul class="list">' + ''.join(exp_row(d, '') for d in exps[:6]) + '</ul>' if exps else empty_e}</section>
<section><div class="sec-head"><h2>최근 회의기록</h2><a href="meetings/index.html">전체 보기</a></div>
{'<ul class="list">' + ''.join(event_row(d, '', 'meetings') for d in meetings[:6]) + '</ul>' if meetings else empty_m}</section>
<section><div class="sec-head"><h2>최근 발표자료</h2><a href="talks/index.html">전체 보기</a></div>
{'<ul class="list">' + ''.join(event_row(d, '', 'talks') for d in talks[:6]) + '</ul>' if talks else empty_t}</section>
</div>'''
    write('index.html', page(site, '홈', home, 0, 'home'))

    # 연구 주제: 개요 글 + 같은 프로젝트 이름의 실험 기록 자동 목록
    body = '<h1>연구</h1>' + ('<div class="cards">' + ''.join(research_card(d, exps, '../') for d in research) + '</div>'
                              if research else '<p class="empty">아직 공개한 연구 주제가 없습니다.</p>')
    write('research/index.html', page(site, '연구', body, 1, 'research'))
    for d in research:
        inside = PART.findall(d['body'])
        article = PART.sub(lambda m: part_html(parts[m[1]]), md(d['body']))
        article = re.sub(r'<!-- idea-priorities: ([^<>\n]+) -->',
                         lambda m: priority_index(exps, m[1].strip()), article)
        if inside:  # 합친 글에 같은 이름의 절이 둘이면 링크가 엉뚱한 곳으로 간다
            ids = re.findall(r'\sid="([^"]+)"', article)
            twice = sorted({i for i in ids if ids.count(i) > 1})
            if twice:
                raise ValueError(f'{d["slug"]}: 이름이 겹치는 절 {twice}')
            article += OPEN_FOLD
        rel = [e for e in exps if d.get('project') and e.get('project') == d.get('project')]
        # 아이디어 후보의 순위는 연구 주제 안에서만 매긴다(여러 연구가 섞인 실험 기록 목록에서는 순위를 보이지 않는다).
        cands = ranked_ideas(rel, d.get('project'))
        names = {e['method_name'] for e in cands if e.get('method_name')}
        sup = [e for e in rel if idea_mark(e) != '1' and e.get('supports') in names]  # 후보의 근거 글은 그 후보 아래에만 보인다
        rest = [e for e in rel if idea_mark(e) != '1' and e.get('supports') not in names]
        cand_html = (f'<section class="related" id="idea-candidates"><div class="sec-head"><h2>{IDEA}</h2></div>'
                     '<p class="small">이 연구 안에서 논문으로 발전시킬 우선순위입니다. '
                     + ('순위를 매긴 날짜와 기준은 <a href="#priorities">연구 가능성 순위</a>에 적었습니다.' if 'id="priorities"' in article else
                        '정확도와 토큰 비용을 함께 평가한 결과, 다른 문항에서의 재현 여부, 후속 실험에서 확인할 수 있는 차이를 기준으로 정했습니다.')
                     + ' 한 줄이 방법 하나이고, 그 방법의 근거가 된 실험 글은 방법 아래에 역할과 함께 묶었습니다.</p>'
                     '<ul class="list">' + ''.join(exp_row(e, '../', show_rank=True, sup=[s for s in sup if s['supports'] == e.get('method_name')])
                                                   for e in cands) + '</ul></section>') if cands else ''
        rel_html = cand_html + (('<section class="related"><div class="sec-head"><h2>관련 실험 기록</h2></div><ul class="list">'
                                 + ''.join(exp_row(e, '../') for e in rest) + '</ul></section>') if rest else '')
        meta = ' · '.join(x for x in [pill(d.get('status')), esc(d.get('project')) if d.get('project') else ''] if x)
        body = f'''<p class="back"><a href="index.html">← 연구</a></p><h1>{esc(d.get('title') or d['slug'])}</h1>
<p class="meta">{meta}</p>{f'<p class="lead">{esc(d.get("summary"))}</p>' if d.get('summary') else ''}<div class="prose">{article}</div>{rel_html}'''
        write(f'research/{d["slug"]}.html', page(site, d.get('title') or d['slug'], body, 1, 'research'))
    for d in parts.values():
        whole = next((r for r in research if r['slug'] == d['part_of'] and d['slug'] in PART.findall(r['body'])), None)
        if not whole:
            raise ValueError(f'{d["slug"]}: {d["part_of"]} 글에 <!-- part: {d["slug"]} --> 자리가 없다')
        write(f'research/{d["slug"]}.html', moved(f'{quote(whole["slug"])}.html', '합친 글로 이동', esc(whole.get('title') or whole['slug']), f'#{d["slug"]}'))

    study_pages(concepts, site, write)

    # 실험 기록 목록: 모두 월별로 표시한다. 여러 연구가 섞인 목록이라 아이디어 후보의 순위는 여기서 매기지 않고 연구 주제 글에서만 보인다.
    projects = sorted({d.get('project') for d in exps if d.get('project')})
    groups = {}
    for d in exps:
        groups.setdefault(d['date'].strftime('%Y년 %m월'), []).append(d)
    sections = []
    for heading, docs in groups.items():
        rows = ''.join(exp_row(d, '../') for d in docs)
        sections.append(f'<section class="month"><h2>{heading}</h2><ul class="list">{rows}</ul></section>')
    chips = ''.join(f'<button type="button" data-status="{esc(s)}">{esc(s)}</button>' for s in STATUSES) + f'<button type="button" data-status="__idea">{IDEA}</button><button type="button" data-status="__noidea">{NOIDEA}</button>'
    opts = ''.join(f'<option value="{esc(p)}">{esc(p)}</option>' for p in projects)
    body = f'''<h1>실험 기록</h1>
<div class="filters" role="group" aria-label="거르기"><button type="button" data-status="" aria-pressed="true">전체</button>{chips}
<label>프로젝트 <select id="proj"><option value="">전체</option>{opts}</select></label><span id="count" class="small"></span></div>
<p class="small">아이디어 후보의 순위는 연구마다 따로 매깁니다. 순위는 <a href="../research/index.html">연구</a>의 각 주제 글 아래에서 볼 수 있습니다.</p>
{''.join(sections) or empty_e}
<script>
(function(){{var st='',pj=document.getElementById('proj');
function apply(){{var n=0;document.querySelectorAll('.month').forEach(function(m){{var v=0;
m.querySelectorAll('.row').forEach(function(r){{var ok=(!st||(st==='__idea'?r.dataset.idea==='1':st==='__noidea'?r.dataset.idea==='x':r.dataset.status===st))&&(!pj.value||r.dataset.project===pj.value);r.hidden=!ok;if(ok)v++;}});
m.hidden=!v;n+=v;}});document.getElementById('count').textContent=n+'개';}}
document.querySelectorAll('.filters button').forEach(function(b){{b.addEventListener('click',function(){{st=b.dataset.status;
document.querySelectorAll('.filters button').forEach(function(x){{x.setAttribute('aria-pressed',x===b);}});apply();}});}});
pj.addEventListener('change',apply);apply();}})();
</script>'''
    write('experiments/index.html', page(site, '실험 기록', body, 1, 'experiments'))
    by_name = {e['method_name']: e['slug'] for e in exps if e.get('method_name')}
    for d in exps:
        meta = ' · '.join(x for x in [d['date'].isoformat(), esc(d.get('project')) if d.get('project') else '', pill(d.get('status')), idea_pill(d),
                                      f'방법 이름 <strong>{esc(d["method_name"])}</strong>' if d.get('method_name') else '',
                                      f'<a href="{quote(by_name[d["supports"]])}.html"><strong>{esc(d["supports"])}</strong></a>의 {esc(d.get("supports_role") or "근거")} 글'
                                      if d.get('supports') in by_name else ''] if x)
        examples = method_examples(d, expanded=True)
        if examples:
            examples = f'<section class="prose" id="method-examples"><h2>방법론 예시</h2>{examples}</section>'
        src = f'<p class="small">원본: {esc(d.get("source"))}</p>' if d.get('source') else ''
        body = f'''<p class="back"><a href="index.html">← 실험 기록</a></p><h1>{esc(d.get('title') or d['slug'])}</h1>
<p class="meta">{meta}</p>{f'<p class="lead">{esc(d.get("summary"))}</p>' if d.get('summary') else ''}{examples}<div class="prose">{md(d['body'])}</div>{src}'''
        write(f'experiments/{d["slug"]}.html', page(site, d.get('title') or d['slug'], body, 1, 'experiments'))

    for section, label, records, empty in [('meetings', '회의기록', meetings, empty_m), ('talks', '발표자료', talks, empty_t)]:
        rows = ''.join(event_row(d, '../', section) for d in records)
        listing = f'<ul class="list">{rows}</ul>' if rows else empty
        write(f'{section}/index.html', page(site, label, f'<h1>{label}</h1>{listing}', 1, section))
        for d in records:
            title = d.get('title') or d['slug']
            meta = ' · '.join(x for x in [d['date'].isoformat(), esc(d.get('event'))] if x)
            summary = f'<p class="lead">{esc(d["summary"])}</p>' if d.get('summary') else ''
            attachment = talk_attachment(d, root) if section == 'talks' else ''
            body = (f'<p class="back"><a href="index.html">← {label}</a></p><h1>{esc(title)}</h1>'
                    f'<p class="meta">{meta}</p>{summary}{attachment}<div class="prose">{md(d["body"])}</div>')
            write(f'{section}/{d["slug"]}.html', page(site, title, body, 1, section))

    # 이미 공유된 발표자료 주소와 절 링크를 새 회의록으로 연결한다.
    moved_meeting = '2026-11-12-qfft-research-meeting.html'
    if (out / 'meetings' / moved_meeting).is_file():
        target = '../meetings/' + moved_meeting
        write('talks/' + moved_meeting, moved(target, '회의기록으로 이동', '11월 12일 QFFT 연구 회의록 열기'))

    # 소개
    body = f'<h1>소개</h1><div class="prose">{md(site.get("about") or site.get("intro"))}</div>' + (f'<ul class="links">{links}</ul>' if links else '')
    write('about.html', page(site, '소개', body, 0, 'about'))
    return out, len(exps), len(talks)


# ── 개발일지 불러오기 ──────────────────────────────────────────────
HEAD = re.compile(r'^## (\d{4}-\d{2}-\d{2})(?:T\S*)?\s*(?:[—–-]\s*)?(.*)$')
CHECKS = [('IP 주소', r'\b\d{1,3}(?:\.\d{1,3}){3}\b'), ('ssh', r'(?i)\bssh\b'), ('/home/ 경로', r'/home/'),
          ('키·비밀번호', r'(?i)api[_ -]?key|access[_ ]?token|password|secret|비밀번호|apikeys')]


def parse_journal(text):
    heads = list(re.finditer(r'^## [^\n]*$', text, re.M))
    out = []
    for i, h in enumerate(heads):
        m = HEAD.match(h.group(0))
        if not m:
            continue
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        title = re.sub(r'(\s*\[[^\]]*\])+\s*$', '', m.group(2)).strip() or m.group(1)
        out.append(dict(date=m.group(1), title=title, raw_title=m.group(2).strip(), body=text[h.end():end].strip('\n')))
    return out


def guess_status(t):
    for status, pat in [('실패', r'실패|FAIL|기각|못 미침'), ('보류', r'보류|HOLD'), ('완료', r'결과|완료'),
                        ('계획', r'사전등록|계획|설계|준비'), ('진행 중', r'실행|진행|재개|시작')]:
        if re.search(pat, t):
            return status
    return '완료'


def summarize(body):
    for para in re.split(r'\n\s*\n', body):
        p = para.strip()
        if not p or p.startswith(('|', '```', '#')):
            continue
        p = re.sub(r'\*\*|`|^[-*]\s+', '', p, flags=re.M).replace('\n', ' ')
        return p[:140] + ('…' if len(p) > 140 else '')
    return ''


def import_journal(path, project, since=None, match=None, dest=None):
    dest = Path(dest or ROOT / 'drafts')  # 저장소에 안 올라가는 폴더. 확인한 것만 content/experiments/ 로 옮긴다
    dest.mkdir(parents=True, exist_ok=True)
    made = skipped = 0
    for e in parse_journal(Path(path).read_text(encoding='utf-8')):
        if (since and e['date'] < since) or (match and match not in e['raw_title']):
            continue
        f = dest / f"{e['date']}-{hashlib.sha1((e['date'] + e['raw_title']).encode()).hexdigest()[:8]}.md"
        if f.exists():
            skipped += 1
            continue
        found = [f'{name} {len(re.findall(p, e["body"]))}' for name, p in CHECKS if re.search(p, e['body'])]
        meta = dict(title=e['title'], date=e['date'], project=project, status=guess_status(e['raw_title']),
                    summary=summarize(e['body']), published=False, source=Path(path).name)
        if found:
            meta['check'] = '공개 전 확인: ' + ', '.join(found)
        f.write_text('---\n' + yaml.safe_dump(meta, allow_unicode=True, sort_keys=False) + '---\n\n' + e['body'] + '\n', encoding='utf-8')
        made += 1
    return made, skipped


def selftest():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / 'static').mkdir()
        (t / 'static' / 'style.css').write_text('body{}')
        (t / 'static' / 'visits.js').write_text('// fixture', encoding='utf-8')
        (t / 'site.yml').write_text('name: 시험\nintro: "**소개**"\nlinks:\n  - label: GitHub\n    url: https://github.com/\n', encoding='utf-8')
        for kind in ('experiments', 'talks', 'meetings', 'research', 'concepts'):
            (t / 'content' / kind).mkdir(parents=True)
        (t / 'content/concepts/attention.md').write_text('---\ntitle: 개념 글\nsummary: 요약\n---\n\n본문\n', encoding='utf-8')
        (t / 'content/concepts/latent.md').write_text('---\ntitle: 잠재 계산\ntrack: middleflow\norder: 1\n---\n설명\n', encoding='utf-8')
        (t / 'content/meetings/minutes.md').write_text('---\ntitle: 주간 회의록\n---\n\n결정 사항\n', encoding='utf-8')
        (t / 'content/research/topic.md').write_text('---\ntitle: 연구 주제\nproject: QFFT\nstatus: 진행 중\nsummary: 요약\n---\n\n본문\n\n<!-- part: chapter -->\n', encoding='utf-8')
        (t / 'content/research/chapter.md').write_text('---\ntitle: 안에 든 글\npart_of: topic\npart_label: 펼치기\n---\n\n<h2 id="inner">속 제목</h2>\n\n### 작은 제목\n\n속 내용\n', encoding='utf-8')
        (t / 'content/research/report.md').write_text('---\ntitle: 비교 보고서\nproject: 분석\n---\n\n<!-- idea-priorities: QFFT -->\n', encoding='utf-8')
        (t / 'content/experiments/2026-11-08-a.md').write_text('---\ntitle: 공개 기록\ndate: 2026-11-08\nstatus: 완료\nproject: QFFT\nidea: true\n---\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n![그림](/uploads/x.png)\n', encoding='utf-8')
        (t / 'content/experiments/2026-11-06-d.md').write_text('---\ntitle: 뺀 기록\ndate: 2026-11-06\nidea: 제외\n---\n본문\n', encoding='utf-8')
        (t / 'content/experiments/2026-11-07-b.md').write_text('---\ntitle: 숨긴 기록\ndate: 2026-11-07\npublished: false\n---\n본문\n', encoding='utf-8')
        (t / 'content/talks/2026-11-03-c.md').write_text('---\ntitle: 회의 발표\ndate: 2026-11-03\nfile: /uploads/meeting.pptx\n---\n', encoding='utf-8')
        for slug, rank in [('2026-10-01-top', 1), ('2026-11-10-second', 2)]:
            path = t / 'content/experiments' / f'{slug}.md'
            meta = dict(idea='후보', idea_rank=rank, project='QFFT')
            if rank == 1:
                meta['method_name'] = 'TopName'
                meta['method_examples'] = [dict(kind='실험 설계 예시', title='부등식 풀기',
                                               problem='1 < x < 3', comparison='두 조건', assessment='정답 2')]
            path.write_text('---\n' + yaml.safe_dump(meta, allow_unicode=True) + '---\n', encoding='utf-8')
        (t / 'content/experiments/2026-11-09-s.md').write_text('---\ntitle: 근거 기록\ndate: 2026-11-09\nproject: QFFT\nsupports: TopName\nsupports_role: 근거 분석\n---\n본문\n', encoding='utf-8')
        (t / 'uploads').mkdir()
        (t / 'uploads/meeting.pptx').write_bytes(b'x')
        (t / '_converted').mkdir()
        (t / '_converted/meeting.pdf').write_bytes(b'%PDF')
        out, ne, nt = build(t, t / '_site')
        assert (ne, nt) == (5, 1)
        assert not (out / 'experiments/2026-11-07-b.html').exists()
        e = (out / 'experiments/2026-11-08-a.html').read_text(encoding='utf-8')
        assert '<table>' in e and 'src="../uploads/x.png"' in e and 'class="pill s2"' in e and 'class="pill idea"' in e
        ix = (out / 'experiments/index.html').read_text(encoding='utf-8')
        meeting = (out / 'meetings/minutes.html').read_text(encoding='utf-8')
        assert '← 회의기록' in meeting and '결정 사항' in meeting
        assert 'meetings/minutes.html' in (out / 'meetings/index.html').read_text(encoding='utf-8')
        assert 'minutes.html' not in (out / 'talks/index.html').read_text(encoding='utf-8')
        top = (out / 'experiments/2026-10-01-top.html').read_text(encoding='utf-8')
        rp = (out / 'research/topic.html').read_text(encoding='utf-8')
        assert '<details class="method-example">' in rp and '<details class="method-example" open>' in top
        assert all('<dd>1 &lt; x &lt; 3</dd>' in page_text for page_text in (rp, top))
        # 다른 글 안에 든 글: 카드는 없고, 접힌 채 그 글 안에 한 번 나오며, 옛 주소는 그 자리로 이어진다
        lists = (out / 'index.html').read_text(encoding='utf-8') + (out / 'research/index.html').read_text(encoding='utf-8')
        assert '안에 든 글' not in lists and lists.count('research/topic.html"') == 2
        assert '<details class="qp-history qp-part" id="chapter"><summary>펼치기</summary>' in rp and rp.count('속 내용') == 1
        assert '<h3 id="inner">속 제목</h3>' in rp and '<h4>작은 제목</h4>' in rp and rp.index('속 내용') < rp.index("addEventListener('hashchange'")
        old = (out / 'research/chapter.html').read_text(encoding='utf-8')
        assert 'location.replace("topic.html" + location.search + (location.hash || "#chapter"))' in old and '속 내용' not in old
        report = (out / 'research/report.html').read_text(encoding='utf-8')
        assert 'class="qp-priorities"' in report and report.index('1순위') < report.index('2순위')
        assert 'TopName' in report and '순위 검토 중' not in report and '숨긴 기록' not in report
        # 순위는 연구 주제 글에서만: 후보가 순위대로 먼저, 그 밖의 글은 뒤에
        assert rp.index(f'<h2>{IDEA}</h2>') < rp.index('>1순위<') < rp.index('2026-10-01-top</a>') < rp.index('>2순위<') < rp.index('>2026-11-10-second</a>') < rp.index('>순위 검토 중<') < rp.index('>공개 기록</a>')
        assert rp.count('>공개 기록</a>') == 1 and rp.count('<strong>TopName</strong>: 2026-10-01-top</a>') == 1
        assert '방법 이름 <strong>TopName</strong>' in top and '<strong>TopName</strong>: 2026-10-01-top</a>' in ix
        # 근거 글은 그 방법 아래에 한 번만, 순위 없이 역할과 함께. 글 머리 줄에는 방법 글로 가는 연결
        assert rp.count('>근거 기록</a>') == 1 and rp.index('2026-10-01-top</a>') < rp.index('근거 분석: <a') < rp.index('>2순위<')
        assert 'href="2026-10-01-top.html"><strong>TopName</strong></a>의 근거 분석 글' in (out / 'experiments/2026-11-09-s.html').read_text(encoding='utf-8')
        # 여러 연구가 섞인 실험 기록 목록에는 순위도 후보 묶음도 없다
        assert '순위<' not in ix and f'<h2>{IDEA}</h2>' not in ix and '<details class="method-example">' not in ix
        assert ix.index('<h2>2026년 11월</h2>') < ix.index('>공개 기록</a>') < ix.index('>뺀 기록</a>') and ix.count('>공개 기록</a>') == 1
        assert ix.index('<h2>2026년 11월</h2>') < ix.index('>2026-11-10-second</a>') and ix.index('<h2>2026년 10월</h2>') < ix.index('2026-10-01-top</a>')
        assert 'data-idea="1"' in ix and 'data-status="__idea"' in ix and 'data-idea="x"' in ix and 'data-status="__noidea"' in ix
        assert 'class="pill noidea"' in (out / 'experiments/2026-11-06-d.html').read_text(encoding='utf-8')
        k = (out / 'talks/2026-11-03-c.html').read_text(encoding='utf-8')
        assert 'data="../uploads/pdf/meeting.pdf"' in k and 'href="../uploads/meeting.pptx" download' in k
        assert (out / 'uploads/pdf/meeting.pdf').exists() and '<strong>소개</strong>' in (out / 'index.html').read_text(encoding='utf-8')
        assert 'href="../experiments/2026-11-08-a.html"' in rp and '숨긴 기록' not in rp and '실험 기록 4개' in (out / 'research/index.html').read_text(encoding='utf-8')
        assert 'href="research/index.html"' in (out / 'index.html').read_text(encoding='utf-8')
        assert 'href="concepts/index.html">개념</a>' in (out / 'index.html').read_text(encoding='utf-8')
        study = (out / 'concepts/index.html').read_text(encoding='utf-8')
        assert study.index('id="cueunbind"') < study.index('href="attention.html"') < study.index('id="middleflow"') < study.index('href="latent.html"')
        assert 'href="latent.html"' not in (out / 'concepts/attention.html').read_text(encoding='utf-8')
        assert 'href="index.html#middleflow"' in (out / 'concepts/latent.html').read_text(encoding='utf-8')
        assert 'href="attention.html"' in (out / 'concepts/index.html').read_text(encoding='utf-8') and '본문' in (out / 'concepts/attention.html').read_text(encoding='utf-8')
        assert 'static/style.css?v=' + hashlib.md5(b'body{}').hexdigest()[:8] in (out / 'index.html').read_text(encoding='utf-8')
        j = t / 'j.md'
        j.write_text('# 일지\n\n## 2026-11-08 — B01 사전등록 [Claude 세션]\n\n**배경.** 서버 10.0.0.1 에 ssh 로 접속.\n\n'
                     '## 2026-11-08 — B01 결과: 사전 기준 통과\n\n결과 문단.\n\n## 정정 이력\n\n| 표 |\n', encoding='utf-8')
        assert import_journal(j, 'QFFT', dest=t / 'imp') == (2, 0) and import_journal(j, 'QFFT', dest=t / 'imp') == (0, 2)
        docs = sorted((t / 'imp').glob('*.md'), key=lambda p: p.read_text(encoding='utf-8'))
        metas = [read_doc(p) for p in docs]
        by = {m['title']: m for m in metas}
        assert by['B01 사전등록']['status'] == '계획' and by['B01 결과: 사전 기준 통과']['status'] == '완료'
        assert all(m['published'] is False for m in metas) and 'IP 주소 1' in by['B01 사전등록']['check']
        assert '정정 이력' not in by['B01 결과: 사전 기준 통과']['body']
    print('selftest 통과')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='연구 홈페이지 생성기')
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('build', help='_site/ 만들기')
    sub.add_parser('selftest', help='스스로 점검')
    ij = sub.add_parser('import-journal', help='개발일지의 날짜별 항목을 비공개 초안으로 불러오기')
    ij.add_argument('journal')
    ij.add_argument('--project', required=True, help='프로젝트 이름(예: QFFT)')
    ij.add_argument('--since', help='이 날짜(YYYY-MM-DD) 이후 항목만')
    ij.add_argument('--match', help='제목에 이 글자가 들어간 항목만')
    a = ap.parse_args()
    if a.cmd == 'build':
        out, ne, nt = build()
        print(f'{out} 생성: 실험 기록 {ne}개, 발표자료 {nt}개')
    elif a.cmd == 'selftest':
        selftest()
    else:
        made, skipped = import_journal(a.journal, a.project, a.since, a.match)
        print(f'새 초안 {made}개, 이미 있어 건너뜀 {skipped}개 → drafts/ (저장소에 안 올라감). 내용을 확인하고 공개할 것만 content/experiments/ 로 옮긴 뒤 published: true 로 바꾸세요.')
    sys.exit(0)

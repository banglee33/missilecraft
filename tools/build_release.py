"""정식 버전 만들기: dev/index.html → index.html

사용법 (레포 맨 위 폴더에서):
    python3 tools/build_release.py 261130.01

하는 일
- dev/index.html에서 테스트 메뉴 버튼과 window.__mc 테스트 줄을 빼요.
- 화면에 보이는 버전을 '개발용' 없이 새 번호로 바꿔요.
- 설명·공유용 meta 태그를 넣어서 index.html로 저장해요.
- sw.js, summary.md, README.md, plan.html의 버전 번호와 날짜도 같이 바꿔요.
"""
import re, sys, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
V = sys.argv[1] if len(sys.argv) > 1 else ''
if not re.fullmatch(r'\d{6}\.\d{2}', V):
    sys.exit('버전은 날짜 6자리.순번 2자리로 써요. 예: 261130.01')
day = datetime.date(2000 + int(V[:2]), int(V[2:4]), int(V[4:6]))

s = (ROOT / 'dev/index.html').read_text(encoding='utf-8')

def rep(a, b):
    global s
    if s.count(a) != 1:
        sys.exit(f'찾을 수 없어요 ({s.count(a)}번): {a[:60]}')
    s = s.replace(a, b)

rep('<button class="dev" data-a="test">테스트용</button>', '')
lines = s.split('\n')
if sum(l.startswith('window.__mc=') for l in lines) != 1:
    sys.exit('window.__mc 줄을 찾을 수 없어요')
s = '\n'.join(l for l in lines if not l.startswith('window.__mc='))
s, n = re.subn(r"const VERSION='[^']*';", f"const VERSION='{V}';", s)
if n != 1:
    sys.exit('VERSION 줄을 찾을 수 없어요')
rep('<meta name="theme-color" content="#0b1020">\n', '''<meta name="description" content="로봇을 조종해 몹을 물리치고 31단계 최종 보스를 잡는 웹 게임. 만든이 뚜민">
<meta name="author" content="뚜민">
<meta name="theme-color" content="#0b1020">
<meta property="og:type" content="website">
<meta property="og:title" content="미사일 크래프트">
<meta property="og:description" content="로봇을 조종해 몹을 물리치고 31단계 최종 보스를 잡는 웹 게임 · 만든이 뚜민">
<meta property="og:url" content="https://missilecraft.ahza.app/">
<meta property="og:image" content="https://missilecraft.ahza.app/thumbnail.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
''')
assert '__mc' not in s and 'data-a="test"' not in s
(ROOT / 'index.html').write_text(s, encoding='utf-8')

def sub(path, pat, new, count=0):
    p = ROOT / path
    t = p.read_text(encoding='utf-8')
    t2, n = re.subn(pat, new, t, count=count)
    if n == 0:
        print(f'  (바꿀 곳 없음: {path})')
    p.write_text(t2, encoding='utf-8')

sub('sw.js', r"const VER='[^']*';", f"const VER='{V}';")
sub('summary.md', r'version: "[^"]*"', f'version: "{V}"')
sub('summary.md', r'updated: \S+', f'updated: {day.isoformat()}')
sub('README.md', r'\| 뚜민 \| \d{6}\.\d{2} \|', f'| 뚜민 | {V} |')
sub('plan.html', r'\d{6}\.\d{2}(?=</b>|\)| \(정식| ·|</footer>)', V)
sub('plan.html', r'작성일 <b>[^<]*</b>', f'작성일 <b>{day.year}년 {day.month}월 {day.day}일</b>')
print('정식 버전', V, '완성: index.html')

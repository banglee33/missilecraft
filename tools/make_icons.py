"""앱 아이콘 만들기: tools/icon.svg, tools/icon-mask.svg → 레포 맨 위 PNG 4개
사용법: python3 tools/make_icons.py   (Playwright와 크롬이 필요해요)"""
import io, pathlib, os
from playwright.sync_api import sync_playwright
from PIL import Image
T = pathlib.Path(__file__).resolve().parent; ROOT = T.parent
jobs = [('icon-512.png', 512, 'icon.svg', True), ('icon-192.png', 192, 'icon.svg', True),
        ('icon-180.png', 180, 'icon.svg', False), ('icon-maskable-512.png', 512, 'icon-mask.svg', False)]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
    for name, sz, src, rounded in jobs:
        svg = (T / src).read_text().replace('<svg ', '<svg width="100%" height="100%" ', 1)
        pg = b.new_page(viewport={'width': sz, 'height': sz})
        r = int(sz * .22) if rounded else 0
        pg.set_content(f'<body style="margin:0;background:transparent"><div style="width:{sz}px;height:{sz}px;border-radius:{r}px;overflow:hidden">{svg}</div></body>')
        pg.wait_for_timeout(200)
        im = Image.open(io.BytesIO(pg.screenshot(omit_background=True)))
        if not rounded: im = im.convert('RGB')   # 아이폰 아이콘과 마스커블 아이콘은 꽉 찬 사각형
        im.save(ROOT / name, optimize=True); print(name)
    b.close()

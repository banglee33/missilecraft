"""빠른 검사: 개발용으로 1→30단계 보스, 31단계 최종 보스, 엔딩까지 가 보고 오류가 없는지 봐요.
정식 버전은 테스트 줄이 빠졌는지, 처음 화면이 뜨는지만 봐요.
사용법: python3 tools/smoke_test.py   (Playwright와 크롬이 필요해요)"""
import pathlib, json, os
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
    pg = b.new_page(viewport={'width': 960, 'height': 540}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto((ROOT / 'dev/index.html').as_uri()); pg.wait_for_timeout(500)
    pg.evaluate("()=>{__mc.save.seenHelp=true;__mc.save.player='테스트';__mc.save.diff='normal'}")
    st = lambda: pg.evaluate("()=>JSON.stringify({ph:__mc.phase,st:__mc.run.stage,mobs:__mc.mobs.length,boss:__mc.boss&&__mc.boss.def.name})")
    for n in ['1', '10', '20', '30']:
        pg.evaluate(f"()=>{{__mc.ACT.title();__mc.ACT.testStage('{n}')}}"); pg.wait_for_timeout(200); print(n, st())
    pg.evaluate("()=>__mc.killAll()"); pg.wait_for_timeout(2800); print('30단계 보스', st())
    pg.evaluate("()=>__mc.hitBoss(9999)"); pg.wait_for_timeout(2600)
    pg.click('[data-a=next]'); pg.wait_for_timeout(2800); print('31단계', st())
    pg.evaluate("()=>{__mc.ACT.title();__mc.ACT.testParts();__mc.ACT.testStage('31')}"); pg.wait_for_timeout(2900)
    for i in range(3):
        pg.keyboard.press('Digit1'); pg.wait_for_timeout(1700)
    pg.evaluate("()=>__mc.hitBoss(999)"); pg.wait_for_timeout(2600)
    print('엔딩', pg.evaluate("()=>__mc.phase"))
    r = b.new_page(); r.on('pageerror', lambda e: errs.append('정식: ' + str(e)))
    r.goto((ROOT / 'index.html').as_uri()); r.wait_for_timeout(500)
    print('정식 버전', r.evaluate("()=>({test:typeof window.__mc, title:document.querySelector('#ov h1')?.textContent.replace(/\\s+/g,''), ver:document.querySelector('#ov .cr, #ov .tt-foot')?.textContent.trim(), intro:!!document.querySelector('#ov .intro')})"))
    print('오류', errs or '없음'); b.close()

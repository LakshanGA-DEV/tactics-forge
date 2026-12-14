"""Navigation must not depend on the page address: every in-app button and link works even if the host
rewrites or blocks the address (#...), as the iPhone Claude app may. Also checks lowercase puzzle addresses."""
import asyncio, json, subprocess, time, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
from playwright.async_api import async_playwright
SITE = str(ROOT / 'app')
D = json.load(open(ROOT / 'app' / 'puzzles.json')); cats = [c for c in D['cats'] if c['ids']]
R = []
def ok(n, c, i=''): R.append(c); print(('PASS ' if c else 'FAIL ') + n, i)
BLOCK_HASH = """(() => {  // simulate a host where changing the address does not trigger the page's navigation
  addEventListener('hashchange', e => e.stopImmediatePropagation(), true);
})();"""
LOWER_HASH = """(() => {  // simulate a host that lower-cases the address before the page sees it
  addEventListener('hashchange', () => { const h = location.hash; if (h !== h.toLowerCase()) history.replaceState(null, '', h.toLowerCase()); }, true);
})();"""
async def main():
    srv = subprocess.Popen(['python3', '-m', 'http.server', '8792', '-d', SITE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch()
            for name, script in [('address blocked', BLOCK_HASH), ('address lower-cased', LOWER_HASH)]:
                ctx = await br.new_context(viewport={'width': 390, 'height': 664}, is_mobile=True, has_touch=True)
                await ctx.add_init_script(script)
                page = await ctx.new_page(); errs = []
                page.on('pageerror', lambda e: errs.append(str(e)))
                await page.goto('http://localhost:8792/'); await page.wait_for_selector('.tracks')
                await page.locator('a.track.tactics').tap(); await page.wait_for_selector('.cat')
                ok(f'{name}: track opens themes', await page.locator('.cat').count() > 40)
                await page.locator('.cat').first.tap(); await page.wait_for_selector('.lvl')
                ok(f'{name}: theme opens levels', await page.locator('.lvl').count() == 10)
                await page.locator('.lvl[data-l="0"]').tap()
                await page.wait_for_selector('#board svg.cm-chessboard', timeout=5000)
                ok(f'{name}: tapping a level opens its first puzzle', await page.locator('#board').get_attribute('data-pid') == cats[0]['ids'][0])
                await page.locator('.crumb a').nth(2).tap(); await page.wait_for_selector('#startLvl')
                await page.locator('#startLvl').tap(); await page.wait_for_selector('#board svg.cm-chessboard', timeout=5000)
                ok(f'{name}: Start level button opens a puzzle', await page.locator('#board').get_attribute('data-pid') == cats[0]['ids'][0])
                await page.locator('.crumb a').nth(2).tap(); await page.wait_for_selector('.pdot')
                await page.locator('.pdot').nth(3).tap(); await page.wait_for_selector('#board svg.cm-chessboard', timeout=5000)
                ok(f'{name}: puzzle button opens that puzzle', await page.locator('#board').get_attribute('data-pid') == cats[0]['ids'][3])
                await page.locator('nav.tabs a[data-tab="coach"]').tap(); await page.wait_for_timeout(300)
                ok(f'{name}: bottom menu works', 'Your coach' in await page.locator('main').inner_text())
                ok(f'{name}: no page errors', not errs, errs[:2]); await ctx.close()
            # an old-style link with a lower-cased Lichess id still finds the puzzle
            page = await br.new_page(); pid = next(i for i in cats[0]['ids'] if i.lower() != i)
            await page.goto(f'http://localhost:8792/#p-0-{pid.lower()}'); await page.wait_for_selector('#board svg.cm-chessboard', timeout=5000)
            ok('lower-cased puzzle id still opens the puzzle', await page.locator('#board').get_attribute('data-pid') == pid, pid)
            await br.close()
    finally:
        srv.terminate()
    print(f'{sum(R)}/{len(R)} passed')
asyncio.run(main())

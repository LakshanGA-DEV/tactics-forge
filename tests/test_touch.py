"""Touch test on an emulated phone (mobile mode, touch screen): solve puzzles with finger taps and with finger drags,
including a promotion, on portrait and landscape sizes."""
import asyncio, json, subprocess, time, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
from playwright.async_api import async_playwright
SITE = str(ROOT / 'app')
D = json.load(open(ROOT / 'app' / 'puzzles.json')); cats = [c for c in D['cats'] if c['ids']]
R = []
def ok(n, c, i=''): R.append(c); print(('PASS ' if c else 'FAIL ') + n, i)
async def main():
    srv = subprocess.Popen(['python3', '-m', 'http.server', '8791', '-d', SITE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch()
            for vw in [(390, 664), (844, 390)]:
                ctx = await br.new_context(viewport={'width': vw[0], 'height': vw[1]}, is_mobile=True, has_touch=True, device_scale_factor=2)
                page = await ctx.new_page(); cdp = await ctx.new_cdp_session(page); errs = []
                page.on('pageerror', lambda e: errs.append(str(e)))
                up = next(i for i, c in enumerate(cats) if c['key'] == 'underPromotion')
                jobs = [(0, cats[0]['ids'][3]), (1, cats[1]['ids'][4]), (8, cats[8]['ids'][5]), (up, cats[up]['ids'][2]), (40, cats[40]['ids'][6]), (60, cats[60]['ids'][7])]
                for n, (ci, pid) in enumerate(jobs):
                    drag = n % 2 == 1
                    fen, ms = D['p'][pid][0], D['p'][pid][1].split(); o = 'black' if fen.split()[1] == 'w' else 'white'
                    await page.goto(f'http://localhost:8791/#p-{ci}-{pid}'); await page.wait_for_selector('#board svg.cm-chessboard'); await page.wait_for_timeout(1300)
                    for i in range(1, len(ms), 2):
                        box = await page.locator('#board svg.cm-chessboard').bounding_box(); w = box['width'] / 8
                        def xy(sq):
                            f, r = ord(sq[0]) - 97, int(sq[1]) - 1
                            x, y = (f, 7 - r) if o == 'white' else (7 - f, r)
                            return box['x'] + w * (x + .5), box['y'] + w * (y + .5)
                        u = ms[i]; a, b = xy(u[:2]), xy(u[2:4])
                        if drag:
                            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': a[0], 'y': a[1]}]})
                            for k in range(1, 13):
                                await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': a[0] + (b[0] - a[0]) * k / 12, 'y': a[1] + (b[1] - a[1]) * k / 12}]})
                                await page.wait_for_timeout(16)
                            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
                        else:
                            await page.touchscreen.tap(*a); await page.wait_for_timeout(150); await page.touchscreen.tap(*b)
                        await page.wait_for_timeout(300)
                        if len(u) == 5 and await page.locator('.promo').count(): await page.locator(f'.promo button[data-x="{u[4]}"]').tap()
                        await page.wait_for_timeout(800)
                    res = await page.locator('.result h3').inner_text() if await page.locator('.result h3').count() else 'not solved'
                    ok(f'{vw} {"finger drag" if drag else "finger taps"} {cats[ci]["key"]}', res == 'Clean solve', res)
                ok(f'{vw} no page errors', not errs, errs[:2]); await ctx.close()
            await br.close()
    finally:
        srv.terminate()
    print(f'{sum(R)}/{len(R)} passed')
asyncio.run(main())

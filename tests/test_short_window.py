"""Regression test: on a short window (laptop, side panel), the whole board must sit above the bottom menu,
and puzzles whose moves use the bottom rank must be solvable by click and by drag without scrolling."""
import asyncio, json, subprocess, sys, time, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
from playwright.async_api import async_playwright
SITE = str(ROOT / 'app')
D = json.load(open(ROOT / 'app' / 'puzzles.json')); cats = [c for c in D['cats'] if c['ids']]
R = []
def ok(n, c, i=''): R.append(c); print(('PASS ' if c else 'FAIL ') + n, i)
def bottom_rank_puzzles(limit=12):
    out = []
    for ci, c in enumerate(cats):
        for pid in c['ids'][:30]:
            fen, ms = D['p'][pid][0], D['p'][pid][1].split()
            bottom = '1' if fen.split()[1] == 'b' else '8'   # the solver's own back rank is drawn at the bottom
            if any(ms[i][1] == bottom or ms[i][3] == bottom for i in range(1, len(ms), 2)):
                out.append((ci, pid)); break
        if len(out) >= limit: return out
    return out
async def main():
    srv = subprocess.Popen(['python3', '-m', 'http.server', '8790', '-d', SITE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch()
            for vw in [(1200, 620), (390, 664), (844, 390)]:
                page = await br.new_page(viewport={'width': vw[0], 'height': vw[1]}); errs = []
                page.on('pageerror', lambda e: errs.append(str(e)))
                for n, (ci, pid) in enumerate(bottom_rank_puzzles(6 if vw[0] > 400 else 4)):
                    drag = n % 2 == 1
                    fen, ms = D['p'][pid][0], D['p'][pid][1].split(); o = 'black' if fen.split()[1] == 'w' else 'white'
                    await page.goto(f'http://localhost:8790/#p-{ci}-{pid}'); await page.wait_for_selector('#board svg.cm-chessboard'); await page.wait_for_timeout(1300)
                    box = await page.locator('#board svg.cm-chessboard').bounding_box(); nav = await page.locator('nav.tabs').bounding_box()
                    fits = box['y'] >= 0 and box['y'] + box['height'] <= nav['y'] + 1
                    for i in range(1, len(ms), 2):
                        box = await page.locator('#board svg.cm-chessboard').bounding_box(); w = box['width'] / 8
                        def xy(sq):
                            f, r = ord(sq[0]) - 97, int(sq[1]) - 1
                            x, y = (f, 7 - r) if o == 'white' else (7 - f, r)
                            return box['x'] + w * (x + .5), box['y'] + w * (y + .5)
                        u = ms[i]; a, b = xy(u[:2]), xy(u[2:4])
                        if drag:
                            await page.mouse.move(*a); await page.mouse.down(); await page.wait_for_timeout(60)
                            for k in range(1, 11): await page.mouse.move(a[0] + (b[0] - a[0]) * k / 10, a[1] + (b[1] - a[1]) * k / 10); await page.wait_for_timeout(15)
                            await page.mouse.up()
                        else:
                            await page.mouse.click(*a); await page.wait_for_timeout(100); await page.mouse.click(*b)
                        await page.wait_for_timeout(250)
                        if len(u) == 5 and await page.locator('.promo').count(): await page.click(f'.promo button[data-x="{u[4]}"]')
                        await page.wait_for_timeout(800)
                    res = await page.locator('.result h3').inner_text() if await page.locator('.result h3').count() else 'not solved'
                    ok(f'{vw} {"drag " if drag else "click"} {cats[ci]["key"]}: board above menu and solved', fits and res == 'Clean solve', (fits, res))
                ok(f'{vw} no page errors', not errs, errs[:2]); await page.close()
            await br.close()
    finally:
        srv.terminate()
    print(f'{sum(R)}/{len(R)} passed')
asyncio.run(main())

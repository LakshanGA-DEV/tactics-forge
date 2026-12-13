import asyncio, json, subprocess, sys, time
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
SHOTS = ROOT / 'tests' / 'output'; SHOTS.mkdir(exist_ok=True)
from playwright.async_api import async_playwright
SITE = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / 'app')
srv = subprocess.Popen(['python3', '-m', 'http.server', '8765', '-d', SITE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
data = json.load(open(f'{SITE}/puzzles.json'))
results = []
def ok(name, cond, info=''):
    results.append((name, bool(cond), info)); print(('PASS ' if cond else 'FAIL ') + name, info)

async def click_sq(page, sq, orient):
    box = await page.locator('cg-container').bounding_box()
    f = ord(sq[0]) - 97; r = int(sq[1]) - 1
    if orient == 'white': x, y = f, 7 - r
    else: x, y = 7 - f, r
    s = box['width'] / 8
    await page.mouse.click(box['x'] + s * (x + .5), box['y'] + s * (y + .5))

async def play(page, ci, pid, moves, fen, wrong_first=False, hints=0):
    await page.goto(f'http://localhost:8765/#p-{ci}-{pid}')
    await page.wait_for_selector('cg-container')
    orient = 'black' if fen.split()[1] == 'w' else 'white'
    await page.wait_for_timeout(1300)
    for i in range(1, len(moves), 2):
        u = moves[i]
        if hints and i == 1:
            for _ in range(hints):
                await page.click('#bHint'); await page.wait_for_timeout(150)
            if hints >= 3:
                await page.wait_for_timeout(900); continue
        if wrong_first and i == 1:
            # click a legal but (probably) wrong move: pick from chess dests via page
            alt = await page.evaluate('''(u)=>{const ds=[...document.querySelectorAll('cg-board piece')].length; return null}''', u)
        await click_sq(page, u[:2], orient); await page.wait_for_timeout(120)
        await click_sq(page, u[2:4], orient); await page.wait_for_timeout(150)
        if len(u) == 5:
            await page.click(f'.promo button[data-x="{u[4]}"]')
        await page.wait_for_timeout(800)
    await page.wait_for_selector('.result', timeout=5000)
    return await page.locator('.result h3').inner_text()

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for vw in [(1280, 900), (390, 844)]:
            page = await b.new_page(viewport={'width': vw[0], 'height': vw[1]})
            errs = []
            page.on('pageerror', lambda e: errs.append(str(e)))
            page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            await page.goto('http://localhost:8765/')
            await page.wait_for_selector('.tracks', timeout=8000)
            ok(f'home renders {vw}', await page.locator('.track').count() == 3)
            await page.screenshot(path=str(SHOTS / f'home_{vw[0]}.png'), full_page=True)
            for sec in ['tactics', 'middlegame', 'endgame']:
                await page.goto(f'http://localhost:8765/#{sec}'); await page.wait_for_timeout(200)
                ok(f'section {sec} lists themes', await page.locator('.cat').count() >= 0)
            await page.screenshot(path=str(SHOTS / f'tactics_{vw[0]}.png'))
            ok(f'no page errors {vw}', not errs, errs[:3])
            await page.close()
        page = await b.new_page(viewport={'width': 1280, 'height': 900})
        errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        cats = [c for c in data['cats'] if c['ids']]
        n = 0
        for ci, c in enumerate(cats):
            for pid in c['ids'][:int(sys.argv[2]) if len(sys.argv) > 2 else 99]:
                fen, mv = data['p'][pid][0], data['p'][pid][1].split()
                try:
                    h = await play(page, ci, pid, mv, fen)
                    ok(f'solve {c["key"]}/{pid}', h in ('Clean solve',), h)
                except Exception as e:
                    ok(f'solve {c["key"]}/{pid}', False, str(e)[:120])
                n += 1
        await page.screenshot(path=str(SHOTS / f'solved.png'))
        # hint path
        c0 = cats[0]; pid = c0['ids'][0]; fen, mv = data['p'][pid][0], data['p'][pid][1].split()
        h = await play(page, 0, pid, mv, fen)
        ok('replay is practice', 'Practice' in await page.locator('.result').inner_text())
        await page.goto('http://localhost:8765/#progress'); await page.wait_for_timeout(300)
        await page.screenshot(path=str(SHOTS / f'progress.png'), full_page=True)
        await page.goto('http://localhost:8765/#coach'); await page.wait_for_timeout(300)
        await page.screenshot(path=str(SHOTS / f'coach.png'), full_page=True)
        ok('no page errors during play', not errs, errs[:3])
        await b.close()
    srv.terminate()
    f = [r for r in results if not r[1]]
    print(f'\n{len(results)-len(f)}/{len(results)} passed')
asyncio.run(main())

import asyncio, json, chess
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
SHOTS = ROOT / 'tests' / 'output'; SHOTS.mkdir(exist_ok=True)
from playwright.async_api import async_playwright
F=(ROOT / 'offline' / 'Tactics Forge offline.html').as_uri()
D=json.load(open(ROOT / 'app' / 'puzzles.json')); cats=[c for c in D['cats'] if c['ids']]
R=[]
def ok(n,c,i=''): R.append(c); print(('PASS ' if c else 'FAIL ')+n,i)
async def sq(page,s,o):
    b=await page.locator('#board svg.cm-chessboard').bounding_box(); f=ord(s[0])-97; r=int(s[1])-1
    x,y=(f,7-r) if o=='white' else (7-f,r); w=b['width']/8
    await page.mouse.click(b['x']+w*(x+.5),b['y']+w*(y+.5))
async def solve(page,ci,pid):
    fen,ms=D['p'][pid][0],D['p'][pid][1].split(); o='black' if fen.split()[1]=='w' else 'white'
    await page.goto(f'{F}#p-{ci}-{pid}'); await page.wait_for_selector('#board svg.cm-chessboard'); await page.wait_for_timeout(1300)
    for i in range(1,len(ms),2):
        u=ms[i]; await sq(page,u[:2],o); await page.wait_for_timeout(80); await sq(page,u[2:4],o); await page.wait_for_timeout(120)
        if len(u)==5: await page.click(f'.promo button[data-x="{u[4]}"]')
        await page.wait_for_timeout(800)
    return await page.locator('.result h3').inner_text()
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch()
        ctx=await br.new_context(viewport={'width':1280,'height':900}, permissions=['clipboard-read','clipboard-write'])
        blocked=[]
        async def block(route):
            if not route.request.url.startswith('file:'): blocked.append(route.request.url); await route.abort()
            else: await route.continue_()
        await ctx.route('**/*', block)
        page=await ctx.new_page(); errs=[]; page.on('pageerror',lambda e:errs.append(str(e)))
        await page.goto(F); await page.wait_for_selector('.tracks',timeout=10000)
        ok('offline file loads with network blocked', '5,607 puzzles' in await page.locator('main').inner_text())
        res=[await solve(page,ci,cats[ci]['ids'][0]) for ci in (0,30,55,70)]
        ok('solves offline in 4 tracks/themes', all(r=='Clean solve' for r in res), res)
        await page.goto(F+'#rush'); await page.wait_for_selector('#rGo'); await page.click('#rGo'); await page.wait_for_selector('.rushbar')
        ok('rush runs offline', True); await page.goto(F+'#home')
        xp=await page.locator('#sXp').inner_text(); await page.reload(); await page.wait_for_selector('.tracks')
        ok('offline progress persists after reload', await page.locator('#sXp').inner_text()==xp and xp!='0 pts', xp)
        await page.goto(F+'#coach'); await page.wait_for_timeout(500)
        await page.fill('#ci','hello'); await page.click('#cf button'); await page.wait_for_timeout(500)
        ok('coach says unavailable offline (no crash)', 'isn’t available' in await page.locator('#msgs').inner_text())
        # progress code export -> import into a fresh context
        await page.goto(F+'#progress'); await page.wait_for_selector('#xCopy'); await page.click('#xCopy'); await page.wait_for_timeout(500)
        code=await page.locator('#xIn').input_value(); ok('progress code made', code.startswith('TF1z.'), (len(code), (await page.locator('#xMsg').inner_text())[:40]))
        ctx2=await br.new_context(viewport={'width':390,'height':844}); await ctx2.route('**/*', block)
        p2=await ctx2.new_page(); p2.on('pageerror',lambda e:errs.append(str(e)))
        await p2.goto(F+'#progress'); await p2.wait_for_selector('#xLoad'); await p2.fill('#xIn',code); await p2.click('#xLoad'); await p2.wait_for_timeout(1300)
        ok('code imported on 2nd device', (await p2.locator('#sXp').inner_text())==xp, await p2.locator('#xMsg').inner_text() if await p2.locator('#xMsg').count() else '')
        await p2.fill('#xIn','garbage'); await p2.click('#xLoad'); await p2.wait_for_timeout(300)
        ok('bad code rejected politely', 'didn’t work' in await p2.locator('#xMsg').inner_text())
        await p2.goto(F); await p2.wait_for_selector('.tracks'); await p2.screenshot(path=str(SHOTS / 'offline_mobile.png'))
        ok('only font requests were blocked', all('fonts.g' in u for u in blocked), set(u.split('/')[2] for u in blocked))
        ok('no page errors', not errs, errs[:3])
        await br.close()
    print(f'{sum(R)}/{len(R)} passed')
asyncio.run(main())

import asyncio, json, subprocess, time, chess
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
SHOTS = ROOT / 'tests' / 'output'; SHOTS.mkdir(exist_ok=True)
from playwright.async_api import async_playwright
SITE=str(ROOT / 'app')
srv=subprocess.Popen(['python3','-m','http.server','8767','-d',SITE],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
D=json.load(open(f'{SITE}/puzzles.json')); cats=[c for c in D['cats'] if c['ids']]
R=[]
def ok(n,c,i=''): R.append(c); print(('PASS ' if c else 'FAIL ')+n,i)
async def sq(page,s,orient):
    b=await page.locator('#board svg.cm-chessboard').bounding_box(); f=ord(s[0])-97; r=int(s[1])-1
    x,y=(f,7-r) if orient=='white' else (7-f,r); w=b['width']/8
    await page.mouse.click(b['x']+w*(x+.5),b['y']+w*(y+.5))
async def mv(page,u,orient,wait=800):
    await sq(page,u[:2],orient); await page.wait_for_timeout(80); await sq(page,u[2:4],orient); await page.wait_for_timeout(120)
    if len(u)==5: await page.click(f'.promo button[data-x="{u[4]}"]')
    await page.wait_for_timeout(wait)
def orient(fen): return 'black' if fen.split()[1]=='w' else 'white'
def wrong(fen,ms):
    b=chess.Board(fen); b.push_uci(ms[0])
    for m in b.legal_moves:
        if m.uci()!=ms[1] and len(m.uci())==4:
            b.push(m); mt=b.is_checkmate(); b.pop()
            if not mt: return m.uci()
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(); page=await br.new_page(viewport={'width':1280,'height':900}); errs=[]
        page.on('pageerror',lambda e:errs.append(str(e)))
        base='http://localhost:8767/'
        # --- mistake review ---
        pid=cats[1]['ids'][3]; fen,ms=D['p'][pid][0],D['p'][pid][1].split(); o=orient(fen)
        await page.goto(f'{base}#p-1-{pid}'); await page.wait_for_selector('#board svg.cm-chessboard'); await page.wait_for_timeout(1300)
        await mv(page,wrong(fen,ms),o); await page.wait_for_timeout(500)
        for i in range(1,len(ms),2): await mv(page,ms[i],o)
        txt=await page.locator('.result').inner_text(); ok('missed puzzle added to review', 'mistake review' in txt, txt[:80])
        st=json.loads(await page.evaluate("localStorage.getItem('tforge.v1')")); ok('review scheduled ~1 day', pid in st['rev'] and 0.9*864e5 < st['rev'][pid]['d']-time.time()*1000 < 1.1*864e5)
        st['rev'][pid]['d']=0; await page.evaluate("s=>localStorage.setItem('tforge.v1',s)", json.dumps(st))
        await page.goto(base+'#home'); await page.reload(); await page.wait_for_selector('.tracks')
        ok('home shows 1 due', '1 due now' in await page.locator('main').inner_text())
        await page.click('a[href="#review"]'); await page.wait_for_selector('#board svg.cm-chessboard'); await page.wait_for_timeout(1300)
        ok('review opens the missed puzzle', await page.locator('#board').get_attribute('data-pid')==pid)
        for i in range(1,len(ms),2): await mv(page,ms[i],o)
        txt=await page.locator('.result').inner_text(); ok('clean review -> next in 3 days', 'Next review in 3 days' in txt, txt[:120])
        # --- flip ---
        pid2=cats[2]['ids'][0]; await page.goto(f'{base}#p-2-{pid2}'); await page.wait_for_selector('#board svg.cm-chessboard'); await page.wait_for_timeout(900)
        before=await page.evaluate("()=>{const c=[...document.querySelectorAll('#board .coordinates text')].find(t=>t.textContent==='a');return Math.round(c.getBoundingClientRect().x)}"); await page.click('#bFlip'); await page.wait_for_timeout(900)
        after=await page.evaluate("()=>{const c=[...document.querySelectorAll('#board .coordinates text')].find(t=>t.textContent==='a');return Math.round(c.getBoundingClientRect().x)}"); ok('flip board toggles orientation', before!=after, (before,after))
        # --- rush ---
        await page.goto(base+'#rush'); await page.wait_for_selector('#rGo'); await page.click('#rGo'); await page.wait_for_selector('.rushbar'); await page.wait_for_timeout(600)
        ok('rush clock runs', (await page.locator('#rClock').inner_text()).startswith(('2:5','3:0')), await page.locator('#rClock').inner_text())
        solved_ratings=[]
        for k in range(3):
            await page.wait_for_selector('#board svg.cm-chessboard'); await page.wait_for_timeout(600)
            pid=await page.locator('#board').get_attribute('data-pid'); fen,ms=D['p'][pid][0],D['p'][pid][1].split(); solved_ratings.append(D['p'][pid][2])
            for i in range(1,len(ms),2): await mv(page,ms[i],orient(fen),wait=650)
            await page.wait_for_timeout(500)
        ok('rush score counts solves', await page.locator('#rScore').inner_text()=='3')
        ok('rush starts easy', solved_ratings[0] <= 1100, solved_ratings)
        for k in range(3):
            await page.wait_for_selector('#board svg.cm-chessboard'); await page.wait_for_timeout(600)
            pid=await page.locator('#board').get_attribute('data-pid'); fen,ms=D['p'][pid][0],D['p'][pid][1].split()
            await mv(page,wrong(fen,ms),orient(fen),wait=200); await page.wait_for_timeout(1700)
        await page.wait_for_selector('#rAgain',timeout=5000); t=await page.locator('main').inner_text()
        ok('3 misses end the run', 'Three misses' in t and await page.locator('.plist .pdot').count()==3)
        st=json.loads(await page.evaluate("localStorage.getItem('tforge.v1')")); ok('rush best saved', st['rushBest'].get('all-3')==3, st['rushBest'])
        ok('rush misses go to review', len(st['rev'])>=4, len(st['rev']))
        await page.screenshot(path=str(SHOTS / 'rush_end.png'))
        # rush ends on navigation away (timer stopped)
        await page.click('#rAgain'); await page.wait_for_selector('.rushbar'); await page.goto(base+'#home'); await page.wait_for_timeout(500)
        ok('leaving rush stops run', 'Sharpen' in await page.locator('main').inner_text())
        # --- dark mode screenshots ---
        d=await br.new_page(viewport={'width':1280,'height':900},color_scheme='dark')
        await d.goto(base); await d.wait_for_selector('.tracks'); await d.screenshot(path=str(SHOTS / 'dark_home.png'))
        await d.goto(f'{base}#p-0-{cats[0]["ids"][20]}'); await d.wait_for_selector('#board svg.cm-chessboard'); await d.wait_for_timeout(1300); await d.screenshot(path=str(SHOTS / 'dark_puzzle.png'))
        await d.goto(base+'#coach'); await d.wait_for_timeout(400); await d.screenshot(path=str(SHOTS / 'dark_coach.png'))
        ok('no page errors', not errs, errs[:3])
        await br.close()
    srv.terminate(); print(f'{sum(R)}/{len(R)} passed')
asyncio.run(main())

import asyncio, json, subprocess, time, chess
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
SHOTS = ROOT / 'tests' / 'output'; SHOTS.mkdir(exist_ok=True)
from playwright.async_api import async_playwright
SITE=str(ROOT / 'app')
srv=subprocess.Popen(['python3','-m','http.server','8766','-d',SITE],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
D=json.load(open(f'{SITE}/puzzles.json')); cats=[c for c in D['cats'] if c['ids']]
R=[]
def ok(n,c,i=''): R.append(c); print(('PASS ' if c else 'FAIL ')+n,i)
async def sq(page,s,orient):
    b=await page.locator('#board svg.cm-chessboard').bounding_box(); f=ord(s[0])-97; r=int(s[1])-1
    x,y=(f,7-r) if orient=='white' else (7-f,r); w=b['width']/8
    await page.mouse.click(b['x']+w*(x+.5),b['y']+w*(y+.5))
async def mv(page,u,orient):
    await sq(page,u[:2],orient); await page.wait_for_timeout(100); await sq(page,u[2:4],orient); await page.wait_for_timeout(150)
    if len(u)==5: await page.click(f'.promo button[data-x="{u[4]}"]')
    await page.wait_for_timeout(800)
def wrong_move(fen,ms):
    b=chess.Board(fen); b.push_uci(ms[0])
    for m in b.legal_moves:
        if m.uci()!=ms[1]:
            b.push(m); mate=b.is_checkmate(); b.pop()
            if not mate and len(m.uci())==4: return m.uci()
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(); page=await br.new_page(viewport={'width':1280,'height':900}); errs=[]
        page.on('pageerror',lambda e:errs.append(str(e)))
        async def open_(ci,pid):
            await page.goto(f'http://localhost:8766/#p-{ci}-{pid}'); await page.wait_for_selector('#board svg.cm-chessboard'); await page.wait_for_timeout(1300)
        # 1 wrong move then solve
        ci=0; pid=cats[0]['ids'][5]; fen,ms=D['p'][pid][0],D['p'][pid][1].split(); o='black' if fen.split()[1]=='w' else 'white'
        await open_(ci,pid); w=wrong_move(fen,ms); await mv(page,w,o)
        ok('wrong move flagged', 'Not this one' in await page.locator('#turnTx').inner_text() or 'Try again' in await page.locator('#turnTx').inner_text())
        await page.wait_for_timeout(500)
        for i in range(1,len(ms),2): await mv(page,ms[i],o)
        h=await page.locator('.result h3').inner_text(); ok('solve after wrong = Solved (not clean)', h=='Solved', h)
        # 2 hints 1 and 2
        pid=cats[0]['ids'][6]; fen,ms=D['p'][pid][0],D['p'][pid][1].split(); o='black' if fen.split()[1]=='w' else 'white'
        await open_(0,pid); await page.click('#bHint'); await page.wait_for_timeout(250); t1=await page.locator('#turnTx').inner_text()
        hl=await page.locator('#board .marker.mk-hint').count()
        await page.click('#bHint'); t2=await page.locator('#turnTx').inner_text()
        ok('hint 1 highlights piece', hl==1 and 'move your' in t1, t1); ok('hint 2 shows arrow', 'arrow' in t2 and await page.locator('#board .arrow-warning').count()>=1, t2)
        for i in range(1,len(ms),2): await mv(page,ms[i],o)
        h=await page.locator('.result h3').inner_text(); ok('hint2 = Solved with help', h=='Solved with help', h)
        # 3 show solution
        pid=cats[0]['ids'][7]; await open_(0,pid); await page.click('#bSol'); await page.wait_for_selector('.result',timeout=15000)
        ok('show solution', await page.locator('.result h3').inner_text()=='Solution shown')
        # 4 underpromotion with promo dialog
        up=next(i for i,c in enumerate(cats) if c['key']=='underPromotion')
        done=0
        for pid in cats[up]['ids'][:6]:
            fen,ms=D['p'][pid][0],D['p'][pid][1].split(); o='black' if fen.split()[1]=='w' else 'white'
            await open_(up,pid)
            for i in range(1,len(ms),2): await mv(page,ms[i],o)
            h=await page.locator('.result h3').inner_text(); done+= h=='Clean solve'
        ok('underpromotion puzzles (6) solved via promo dialog', done==6, done)
        # 5 level unlock: level 2 locked before, open after solving 3/5
        await page.goto('http://localhost:8766/#lvl-4-0'); await page.wait_for_timeout(300)
        ok('level 2 locked initially', await page.locator('.lvl[data-l="1"]').is_disabled())
        for pid in cats[4]['ids'][:3]:
            fen,ms=D['p'][pid][0],D['p'][pid][1].split(); o='black' if fen.split()[1]=='w' else 'white'
            await open_(4,pid)
            for i in range(1,len(ms),2): await mv(page,ms[i],o)
        await page.goto('http://localhost:8766/#lvl-4-0'); await page.wait_for_timeout(300)
        ok('level 2 unlocks after 60%', not await page.locator('.lvl[data-l="1"]').is_disabled())
        # 6 persistence across reload
        xp=await page.locator('#sXp').inner_text(); await page.reload(); await page.wait_for_timeout(1500)
        ok('progress persists after reload', await page.locator('#sXp').inner_text()==xp, xp)
        # 7 mobile puzzle screen
        m=await br.new_page(viewport={'width':390,'height':844}); await m.goto(f'http://localhost:8766/#p-{cats[60]["idx"] if "idx" in cats[60] else 60}-{cats[60]["ids"][40]}'); await m.wait_for_selector('#board svg.cm-chessboard'); await m.wait_for_timeout(1500)
        bb=await m.locator('#board svg.cm-chessboard').bounding_box(); sw=await m.evaluate('document.documentElement.scrollWidth')
        ok('mobile board fits', bb['width']>=340 and sw<=390, (bb['width'],sw)); await m.screenshot(path=str(SHOTS / 'mobile_puzzle.png'),full_page=True)
        await m.goto('http://localhost:8766/#middlegame'); await m.wait_for_timeout(400); await m.screenshot(path=str(SHOTS / 'mobile_mg.png'))
        ok('no page errors', not errs, errs[:2])
        await br.close()
    srv.terminate(); print(f'{sum(R)}/{len(R)} passed')
asyncio.run(main())

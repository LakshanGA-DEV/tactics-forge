"""Independent audit of the packaged puzzles.json (re-checks everything from the output file alone)."""
import json, sys, collections, statistics
import chess
from categories import CATEGORIES
USAGE = 'Usage: python3 audit.py <puzzles.json> [audit.json]\n  audit.json is optional: without it the per-category report is printed but not saved.'
if len(sys.argv) < 2: sys.exit(USAGE)
D = json.load(open(sys.argv[1])); P = D['p']
spec = {c['key']: c for c in CATEGORIES}
problems = collections.Counter(); per = []
def solve_check(fen, moves, themes):
    b = chess.Board(fen)
    if not b.is_valid(): return 'invalid position'
    ms = moves.split()
    if len(ms) % 2: return 'odd length'
    for u in ms:
        m = chess.Move.from_uci(u)
        if m not in b.legal_moves: return 'illegal'
        b.push(m)
    t = themes.split()
    if 'mate' in t and not b.is_checkmate(): return 'no mate'
    if 'windmill' in t:
        from windmill import is_windmill
        if not is_windmill(fen, moves): return 'not a windmill'
    for k in range(1, 5):
        if f'mateIn{k}' in t and len(ms) // 2 != k: return 'mate length'
    # final position must not be a stalemate/draw for winning puzzles
    if b.is_stalemate() and 'equality' not in t: return 'unexpected stalemate'
    return None
checked = set()
for id_, a in P.items():
    r = solve_check(a[0], a[1], a[3])
    if r: problems[r] += 1
    checked.add(id_)
for c in D['cats']:
    ids = c['ids']; rs = [P[i][2] for i in ids]
    issues = []
    if len(set(ids)) != len(ids): issues.append('dup ids')
    if rs != sorted(rs): issues.append('not sorted')
    if min(rs) < 1000 or max(rs) > 2800: issues.append('rating out of range')
    sp = spec.get(c['key'])
    if sp:
        for i in ids:
            th = set(P[i][3].split())
            if not set(sp['all']) <= th or (sp['any'] and not th & set(sp['any'])): issues.append('theme mismatch ' + i); break
        if len(ids) < sp['n']: issues.append(f'short {len(ids)}/{sp["n"]}')
    tiers = [sum(lo <= r <= hi for r in rs) for lo, hi in ((1000,1399),(1400,1799),(1800,2199),(2200,2800))]
    src = collections.Counter(P[i][5] for i in ids)
    per.append((c['section'], c['key'], len(ids), min(rs), max(rs), c['median'], tiers, dict(src), issues))
print('puzzles checked:', len(checked), 'problems:', dict(problems) or 'none')
bad = [p for p in per if p[-1]]
print('categories:', len(per), 'with issues:', len(bad))
for p in bad: print('  ', p)
if len(sys.argv) > 2: json.dump([dict(section=s, key=k, n=n, min=a, max=b, median=m, tiers=t, sources=src, issues=i) for s, k, n, a, b, m, t, src, i in per], open(sys.argv[2], 'w'), indent=1)
else: print('per-category report not saved (no audit.json path given)')
# summary
for sec in ('tactics', 'middlegame', 'endgame'):
    ps = [p for p in per if p[0] == sec]
    print(sec, 'themes', len(ps), 'puzzles', sum(p[2] for p in ps), 'unique', len({i for c in D['cats'] if c['section']==sec for i in c['ids']}))
mg = [p for p in per if p[0] == 'middlegame']
print('middlegame sources:', {p[1]: p[7] for p in mg})

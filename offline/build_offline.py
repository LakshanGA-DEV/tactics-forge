"""Make one self-contained HTML file: app code, libraries, board CSS and all puzzles inlined."""
import re, json, subprocess, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
site = ROOT / 'app'; out = ROOT / 'offline' / 'build'; out.mkdir(exist_ok=True)
html = (site / 'index.html').read_text()
m = re.search(r'<script type="module">\n(.*?)</script>', html, re.S)
app = m.group(1)
(out / 'chess.js').write_text((site / 'chess.js').read_text())
for name in ('board.js', 'cm-chessboard.js'):
    (out / name).write_text((site / name).read_text())
(out / 'entry.js').write_text(app)
subprocess.run([str(ROOT / 'node_modules' / '.bin' / 'esbuild'), str(out / 'entry.js'), '--bundle', '--format=iife', '--minify', '--target=es2020', f'--outfile={out / "bundle.js"}'], check=True)
bundle = (out / 'bundle.js').read_text().replace('</script', '<\\/script')
data = json.loads((site / 'puzzles.json').read_text())
djs = json.dumps(data, separators=(',', ':')).replace('<', '\\u003c')
css = (site / 'board.css').read_text()
page = html.replace('<link rel="stylesheet" href="board.css">', '<style>\n' + css + '\n</style>')
page = page.replace(m.group(0), '<script type="application/json" id="pzdata">' + djs + '</script>\n<script>\n' + bundle + '\n</script>')
page = page.replace('<title>Tactics Forge</title>', '<title>Tactics Forge (offline)</title>')
(ROOT / 'offline' / 'Tactics Forge offline.html').write_text(page)
print('bytes', len(page.encode()))
